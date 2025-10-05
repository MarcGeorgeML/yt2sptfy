# yt2spty

Tool to transfer a YouTube Music playlist to Spotify.

Setup
- Activate your existing conda env named `yt-spotify`.
- Install dependencies:

```cmd
pip install -r requirements.txt
```

Environment variables
- Create a `.env` file in the project directory with the following keys:

- SPOTIPY_CLIENT_ID
- SPOTIPY_CLIENT_SECRET
- SPOTIPY_REDIRECT_URI
- SPOTIPY_USERNAME  # your Spotify username (optional if using oauth)

How to create a Spotify Developer app and register the Redirect URI

1. Sign in to the Spotify Developer Dashboard:
	- Visit https://developer.spotify.com/dashboard and log in with your Spotify account.

2. Create a new app:
	- Click "Create an App" and enter a name and description.
	- After creation, open the app to see the Client ID and Client Secret.

3. Add a Redirect URI:
	- In the app settings, find "Edit Settings" and locate the "Redirect URIs" section.
	- Add a Redirect URI that you control. For local development the recommended value is:

	  http://localhost:8888/callback

	- Click "Add" and then "Save". The redirect URI you add here must match `SPOTIPY_REDIRECT_URI` in your `.env` exactly (including scheme, host, port and path).

4. Fill your `.env` file (example):

```
SPOTIPY_CLIENT_ID=your_client_id_here
SPOTIPY_CLIENT_SECRET=your_client_secret_here
SPOTIPY_REDIRECT_URI=http://localhost:8888/callback
# Optional:
SPOTIPY_USERNAME=your_spotify_username
```

5. Security reminder: never commit your `.env` or credentials to source control. Add `.env` to your `.gitignore`.

If you need a public HTTPS redirect (for remote runs), consider using a tunneling service like ngrok and register the generated https URL (for example `https://abcd.ngrok.io/callback`) as the Redirect URI in the Dashboard.

Usage

Run:

```cmd
python main.py --yt-playlist-url "<youtube-music-playlist-url>" --spotify-playlist-name "My New Playlist"
```

Notes
- This script extracts video titles from a YouTube Music playlist then searches Spotify for each track and adds the first match to a newly created Spotify playlist.
- It requires you to configure Spotify API credentials. See https://developer.spotify.com for details.
