import os
import time
from flask import Flask, session, request, redirect, url_for, render_template, jsonify
from dotenv import load_dotenv
import spotipy

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
# A secret key is required for session management.
# In a production app, you'd want this to be a complex, static value.
app.secret_key = os.urandom(64)

# Spotify API credentials from .env file
SPOTIPY_CLIENT_ID = os.getenv('SPOTIPY_CLIENT_ID')
SPOTIPY_CLIENT_SECRET = os.getenv('SPOTIPY_CLIENT_SECRET')
SPOTIPY_REDIRECT_URI = os.getenv('SPOTIPY_REDIRECT_URI')

# Scope defines what permissions the app is asking for from the user.
# "playlist-modify-public" allows creating public playlists.
SCOPE = "playlist-modify-public user-library-read"

# --- Authentication Routes ---

def create_spotify_oauth():
    """Creates a SpotifyOAuth object for handling authentication."""
    return spotipy.SpotifyOAuth(
        client_id=SPOTIPY_CLIENT_ID,
        client_secret=SPOTIPY_CLIENT_SECRET,
        redirect_uri=url_for('callback', _external=True),
        scope=SCOPE
    )

@app.route('/')
def index():
    """
    Main page. If the user is not logged in, they are redirected to the login page.
    Otherwise, the main interface is displayed (to be implemented).
    """
    token_info = session.get('token_info', None)
    if not token_info:
        return redirect(url_for('login'))

    # If logged in, render the main application page.
    return render_template('index.html')


@app.route('/login')
def login():
    """Redirects the user to Spotify's authorization page."""
    sp_oauth = create_spotify_oauth()
    auth_url = sp_oauth.get_authorize_url()
    return redirect(auth_url)

@app.route('/callback')
def callback():
    """
    This is the redirect URI. Spotify sends the user back here after authorization.
    We exchange the authorization code for an access token and store it in the session.
    """
    sp_oauth = create_spotify_oauth()
    session.clear()
    code = request.args.get('code')
    token_info = sp_oauth.get_access_token(code)
    session['token_info'] = token_info
    return redirect(url_for('index'))

@app.route('/logout')
def logout():
    """Logs the user out by clearing the session."""
    session.clear()
    return redirect(url_for('index'))

# --- Helper Functions ---

def get_token():
    """
    Checks if a token is available and not expired. If it's expired, it refreshes it.
    Returns the token info dictionary.
    """
    token_info = session.get('token_info', None)
    if not token_info:
        # User not logged in, redirect to login
        raise Exception("User not logged in")

    now = int(time.time())
    is_expired = token_info['expires_at'] - now < 60  # 60 seconds buffer
    if is_expired:
        sp_oauth = create_spotify_oauth()
        token_info = sp_oauth.refresh_access_token(token_info['refresh_token'])
        session['token_info'] = token_info

    return token_info

# --- Main Application Logic ---

@app.route('/recommendations', methods=['POST'])
def get_recommendations():
    """
    Generates track recommendations based on form data.
    """
    try:
        token_info = get_token()
    except Exception:
        return jsonify({'error': 'User not logged in'}), 401

    sp = spotipy.Spotify(auth=token_info['access_token'])
    data = request.json

    # --- Process form data ---
    seed_artists = data.get('seed_artists', [])
    seed_genres = data.get('seed_genres', [])

    artist_ids = []
    if seed_artists:
        for artist_name in seed_artists:
            results = sp.search(q=f'artist:{artist_name.strip()}', type='artist', limit=1)
            if results['artists']['items']:
                artist_ids.append(results['artists']['items'][0]['id'])

    # Validate that we have at least one seed
    if not artist_ids and not seed_genres:
        return jsonify({'error': 'Please provide at least one seed artist or genre.'}), 400

    # --- Map mood and discovery to Spotify parameters ---
    params = {'limit': 20}

    # Discovery Level
    if data['discovery_level'] == 'hidden_gems':
        params['max_popularity'] = 50
    else: # 'hits'
        params['min_popularity'] = 50

    # Mood
    mood = data['mood']
    if mood == 'energetic':
        params['min_energy'] = 0.7
        params['min_danceability'] = 0.6
    elif mood == 'chill':
        params['max_energy'] = 0.5
        params['max_acousticness'] = 0.7
    elif mood == 'dance':
        params['min_danceability'] = 0.7
    elif mood == 'acoustic':
        params['min_acousticness'] = 0.7
    elif mood == 'sad':
        params['max_valence'] = 0.3 # Valence is musical positiveness
        params['max_energy'] = 0.4

    # --- Get recommendations ---
    try:
        recommendations = sp.recommendations(
            seed_artists=artist_ids[:2], # API limit of 5 total seeds
            seed_genres=seed_genres[:2],
            **params
        )

        tracks = []
        for track in recommendations['tracks']:
            tracks.append({
                'id': track['id'],
                'name': track['name'],
                'artist': track['artists'][0]['name'],
                'album_art': track['album']['images'][2]['url'] if len(track['album']['images']) > 2 else 'https://via.placeholder.com/64'
            })

        return jsonify(tracks)

    except spotipy.SpotifyException as e:
        return jsonify({'error': f'Spotify API error: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': f'An unexpected error occurred: {str(e)}'}), 500

@app.route('/create_playlist', methods=['POST'])
def create_playlist():
    """
    Creates a new playlist and adds tracks to it.
    """
    try:
        token_info = get_token()
    except Exception:
        return jsonify({'error': 'User not logged in'}), 401

    sp = spotipy.Spotify(auth=token_info['access_token'])
    data = request.json
    playlist_name = data.get('name')
    track_ids = data.get('track_ids')

    if not playlist_name or not track_ids:
        return jsonify({'error': 'Playlist name and track IDs are required.'}), 400

    try:
        # Get current user's ID
        user_info = sp.current_user()
        user_id = user_info['id']

        # Create the playlist
        playlist = sp.user_playlist_create(user=user_id, name=playlist_name, public=True)
        playlist_id = playlist['id']

        # Add tracks to the playlist
        sp.user_playlist_add_tracks(user=user_id, playlist_id=playlist_id, tracks=track_ids)

        return jsonify({'success': True, 'playlist_url': playlist['external_urls']['spotify']})

    except spotipy.SpotifyException as e:
        return jsonify({'error': f'Spotify API error: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': f'An unexpected error occurred: {str(e)}'}), 500


if __name__ == '__main__':
    # Using debug=True is fine for development, but should be turned off for production.
    # use_reloader=False is added to prevent issues in this environment.
    app.run(debug=True, use_reloader=False)
