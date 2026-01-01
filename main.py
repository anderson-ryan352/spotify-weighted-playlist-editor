from dotenv import load_dotenv
import os
import logging
from spotifyclient import SpotifyClient
from flask import Flask, render_template, request, flash, redirect

# Setup logger for the web app
logger = logging.getLogger(__name__)

load_dotenv()

client_id = os.getenv("CLIENT_ID")
client_secret = os.getenv("CLIENT_SECRET")

app = Flask(__name__)
app.secret_key = client_secret
client = SpotifyClient(client_id, client_secret)

@app.route("/hello")
def index():
    return render_template("index.html")

@app.route("/login", methods=['POST', 'GET'])
def greeter():
    r = client.auth()
    return redirect(r.url)

@app.route("/updatePlaylist", methods=['GET', 'POST']) 
def updatePlaylist():
    # Convert form data to a dictionary
    data = request.form.to_dict()
    
    # In HTML, the first element usually identifies the playlist_id
    # We iterate through and send the commands to the client engine
    playlist_id = data.get('update')
    logger.info(f"Web interface requested update for playlist: {playlist_id}")

    for trackURI, count in data.items():
        if trackURI == 'update':
            continue
        
        # Ceck if count is NOT an empty string. 
        # This allows "0" to pass through correctly.
        if count != "":
            client.update_playlist(playlist_id, trackURI, int(count))

    # Redirect back to refresh the view
    r = client.auth()
    return redirect(r.url)

@app.route("/callback", methods=['GET', 'POST']) 
def login():
    client.parse_auth_code(request.url)
    client.request_token()

    playlists = client.get_current_users_playlists()
    res = []
    for playlist_name, playlist_id, tracklist in playlists:
        res.append((playlist_name, playlist_id, tracklist))

    return render_template("index.html", value=res)

@app.route("/token")
def tokenAuth():
    flash(client.access_token)
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)