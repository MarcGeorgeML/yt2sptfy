import argparse
import os
import sys
import time
from typing import List

from dotenv import load_dotenv
import yt_dlp
import spotipy
from spotipy.oauth2 import SpotifyOAuth


def extract_titles_from_yt_playlist(playlist_url: str) -> List[str]:
    """Use yt-dlp to extract video titles from a YouTube Music playlist URL."""
    ydl_opts = {
        'quiet': True,
        'skip_download': True,
        'extract_flat': True,  # faster; we only need metadata
        'dump_single_json': True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(playlist_url, download=False)

    titles = []
    # playlist entries may be under 'entries'
    entries = info.get('entries') if isinstance(info, dict) else None
    if entries:
        for e in entries:
            title = e.get('title')
            if title:
                titles.append(title)
    else:
        # fallback: if single video
        title = info.get('title') if isinstance(info, dict) else None
        if title:
            titles.append(title)

    return titles


def spotify_auth(scope: str = 'playlist-modify-public playlist-modify-private') -> spotipy.Spotify:
    """Authenticate with Spotify using Spotipy and environment variables from .env."""
    sp_oauth = SpotifyOAuth(scope=scope)
    sp = spotipy.Spotify(auth_manager=sp_oauth)
    return sp


def find_spotify_track(sp: spotipy.Spotify, query: str):
    """Search Spotify for a query (title possibly including artist). Return track uri or None."""
    try:
        res = sp.search(q=query, type='track', limit=1)
    except Exception as e:
        print(f"Spotify search error for '{query}': {e}")
        return None

    tracks = res.get('tracks', {}).get('items', [])
    if not tracks:
        return None
    return tracks[0]['uri']


def create_spotify_playlist(sp: spotipy.Spotify, user_id: str, name: str, public: bool = False, description: str = ''):
    pl = sp.user_playlist_create(user=user_id, name=name, public=public, description=description)
    return pl['id']


def chunked(iterable, n):
    for i in range(0, len(iterable), n):
        yield iterable[i:i + n]


def main():
    parser = argparse.ArgumentParser(description='Transfer YouTube Music playlist to Spotify')
    parser.add_argument('--yt-playlist-url', required=True, help='YouTube Music playlist URL')
    parser.add_argument('--spotify-playlist-name', required=True, help='Name for the new Spotify playlist')
    parser.add_argument('--public', action='store_true', help='Make the new Spotify playlist public')
    parser.add_argument('--dry-run', action='store_true', help='Print extracted titles and exit without calling Spotify')
    args = parser.parse_args()

    # load .env (for dry-run it's harmless)
    load_dotenv()

    print('Extracting titles from YouTube Music playlist...')
    titles = extract_titles_from_yt_playlist(args.yt_playlist_url)
    print(f'Found {len(titles)} tracks in the YouTube Music playlist')

    if args.dry_run:
        print('\nDry run enabled — the following titles were extracted:')
        for i, t in enumerate(titles, start=1):
            print(f"{i}. {t}")
        print('\nDry run complete — no calls were made to Spotify.')
        sys.exit(0)

    if not titles:
        print('No titles found, exiting.')
        sys.exit(1)

    sp = spotify_auth()

    user = sp.current_user()
    user_id = user['id']
    print(f'Authenticated to Spotify as {user_id}')

    playlist_id = create_spotify_playlist(sp, user_id, args.spotify_playlist_name, public=args.public,
                                          description=f'Migrated from {args.yt_playlist_url}')
    print(f'Created Spotify playlist {args.spotify_playlist_name} (id: {playlist_id})')

    track_uris = []
    for t in titles:
        # Try searching by title directly; could be improved by parsing artist from title
        uri = find_spotify_track(sp, t)
        if uri:
            track_uris.append(uri)
            print(f'Found on Spotify: {t} -> {uri}')
        else:
            print(f'No match for: {t}')
        # polite rate limit
        time.sleep(0.1)

    if not track_uris:
        print('No tracks found on Spotify to add.')
        sys.exit(1)

    # add tracks in chunks of 100
    print(f'Adding {len(track_uris)} tracks to Spotify playlist...')
    for chunk in chunked(track_uris, 100):
        sp.playlist_add_items(playlist_id, chunk)

    print('Done!')


if __name__ == '__main__':
    main()
