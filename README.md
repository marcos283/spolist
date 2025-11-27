# Spotify Playlist Creator

This is a simple web application that helps you discover new music and create custom Spotify playlists based on your taste. You can provide seed artists and genres, and fine-tune the recommendations based on popularity and mood.

## Features

-   **Discover Music:** Get a list of 20 recommended tracks from Spotify.
-   **Multiple Seeds:** Use a combination of your favorite artists and genres.
-   **Fine-Tuning:**
    -   **Discovery Level:** Choose between popular "Hits" or lesser-known "Hidden Gems".
    -   **Mood:** Select a mood like Energetic, Chill, or Danceable to match your vibe.
-   **Create on Spotify:** Generate a draft, edit the name, and create the playlist directly in your Spotify account with one click.

## How to Run This Project

### 1. Prerequisites

-   Python 3.x
-   A Spotify account
-   A Spotify for Developers application to get API credentials.

### 2. Installation

Clone the repository and install the required Python packages.

```bash
# Clone the repository (if you haven't already)
git clone <repository-url>
cd <repository-directory>

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment Variables

This project requires API credentials to connect to Spotify.

1.  **Create a Spotify App:**
    -   Go to the [Spotify Developer Dashboard](https://developer.spotify.com/dashboard/).
    -   Log in and click "Create an App".
    -   Give it a name and description.
    -   Once created, you will see your **Client ID** and **Client Secret**.

2.  **Set the Redirect URI:**
    -   In your Spotify App settings, click "Edit Settings".
    -   In the "Redirect URIs" field, add the following URL: `http://127.0.0.1:5000/callback`
    -   Click "Save".

3.  **Create the `.env` file:**
    -   Rename the `.env.example` file to `.env`.
    -   Open the `.env` file and replace the placeholder values with your actual credentials.

    ```
    SPOTIPY_CLIENT_ID='YOUR_SPOTIFY_CLIENT_ID'
    SPOTIPY_CLIENT_SECRET='YOUR_SPOTIFY_CLIENT_SECRET'
    SPOTIPY_REDIRECT_URI='http://127.0.0.1:5000/callback'
    ```

### 4. Run the Application

Once the dependencies are installed and the `.env` file is configured, you can start the Flask web server.

```bash
python app.py
```

The application will be running at `http://127.0.0.1:5000`. Open this URL in your web browser to start using the Playlist Creator. You will be prompted to log in with your Spotify account.
