import json
import requests
import logging
from logging.handlers import RotatingFileHandler

from oauthlib.oauth2 import BackendApplicationClient
from requests_oauthlib import OAuth2Session
from urllib.parse import urlparse, parse_qs

from track import Track
from playlist import Playlist

# Industrialized Logging Configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        RotatingFileHandler("spotify_app.log", maxBytes=1000000, backupCount=3),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class SpotifyClient:
    client_id = None
    client_secret = None
    refresh_token = None
    access_token = None
    state = None
    auth_code = None
    token_json = None

    def __init__(self, client_id, client_secret):
        self.client_id = client_id
        self.client_secret = client_secret

    def parse_auth_code(self, url):
        query = urlparse(url).query
        params = parse_qs(query)

        self.auth_code = params.get('code', [None])[0]
        callback_state = params.get('state', [None])[0]

        if not self.validate_state(callback_state):
            logger.error("State mismatch! Security risk detected.")
            return

    def validate_state(self, state):
        return self.state == state

    def request_token(self):
        redirect_uri = 'http://127.0.0.1:5000/callback'
        data = {
            'grant_type': 'authorization_code',
            'code': f"{self.auth_code}",
            'redirect_uri' : f"{redirect_uri}",
            'client_id': f"{self.client_id}",
            'client_secret': f"{self.client_secret}"
        }
        r = requests.post('https://accounts.spotify.com/api/token', data=data)
        self.token_json = r.json()
        self.access_token = self.token_json.get('access_token')
        self.refresh_token = self.token_json.get('refresh_token')
        logger.info("Access and Refresh tokens acquired.")

    def request_refresh_token(self):
        data = {
            'grant_type': 'refresh_token',
            'refresh_token': self.refresh_token,
            'client_id': self.client_id,
            'client_secret': self.client_secret
        }
        r = requests.post('https://accounts.spotify.com/api/token', data=data)
        if r.status_code == 200:
            self.access_token = r.json().get('access_token')
            logger.info("Access token refreshed successfully.")
        else:
            logger.error(f"Failed to refresh token: {r.text}")

    def auth(self):
        self.state = "123456789abcdefg"
        scope = 'user-read-private user-read-email playlist-read-private playlist-read-collaborative playlist-modify-private playlist-modify-public'
        redirect_uri = 'http://127.0.0.1:5000/callback'

        r = requests.get('https://accounts.spotify.com/authorize?', {
            'response_type': 'code',
            'client_id' : self.client_id,
            'scope': scope,
            'redirect_uri': redirect_uri,
            'state': self.state,
        })
        return r

    def get_current_users_playlists(self):
        header = {'Authorization' : 'Bearer ' + f"{self.access_token}"}
        playlists = []
        r = requests.get('https://api.spotify.com/v1/me/playlists', headers=header)

        if r.status_code == 401:
            logger.warning("Access token expired. Attempting refresh.")
            self.request_refresh_token()
            return self.get_current_users_playlists() # Retry after refresh
        elif r.status_code != 200:
            logger.error(f"Spotify API Error {r.status_code}: {r.text}")
            return []
        
        for item in r.json().get('items', []):
            if item['owner']['display_name'] == 'Spotify':
                continue 
            tracks = self.get_playlist_songs(item['id'])
            playlists.append((item['name'], item['id'], tracks))
        return playlists
    
    def get_playlist_songs(self, playlist_id):
        header = {'Authorization' : 'Bearer ' + f"{self.access_token}"}
        url = f'https://api.spotify.com/v1/playlists/{playlist_id}/tracks'
        songs = requests.get(url, headers=header)
        
        songCount = {}
        total = songs.json().get('total', 0)
        logger.info(f"Retrieved playlist {playlist_id} with {total} total tracks.")

        for item in songs.json().get('items', []):
            songKey = (item['track']['name'], item['track']['uri'])
            songCount[songKey] = 1 + songCount.get(songKey, 0)
        return songCount.items()

    def update_playlist(self, playlist_id, song_uri, new_song_count):
        header = {'Authorization' : 'Bearer ' + f"{self.access_token}"}
        url = f'https://api.spotify.com/v1/playlists/{playlist_id}/tracks'

        # Fetch current state
        response = requests.get(url, headers=header)
        if response.status_code != 200:
            logger.error(f"Sync failed for {playlist_id}. Status: {response.status_code}")
            return

        songs_data = response.json()
        
        target_uri = song_uri.strip()
        cur_song_count = 0
        for item in songs_data.get('items', []):
            if item['track']['uri'].strip() == target_uri:
                cur_song_count += 1
                
        logger.info(f"Track: {target_uri} | Current: {cur_song_count} | Target: {new_song_count}")

        if cur_song_count == new_song_count:
            return
        
        if cur_song_count < new_song_count:
            num_to_add = new_song_count - cur_song_count
            logger.info(f"Adding {num_to_add} instance(s) of {target_uri}")
            data = {"uris": [target_uri] * num_to_add}
            res = requests.post(url, data=json.dumps(data), headers=header)
            logger.info(f"POST result: {res.status_code}")
        else:
            logger.info(f"Reducing {target_uri}. Executing Delete-then-Re-add.")
            
            # Spotify requires 'tracks' key with objects for DELETE
            delete_data = {
                "tracks": [{"uri": target_uri}]
            }
            del_res = requests.delete(url, data=json.dumps(delete_data), headers=header)
            logger.info(f"DELETE result: {del_res.status_code}")

            if new_song_count > 0:
                add_data = {"uris": [target_uri] * new_song_count}
                res = requests.post(url, data=json.dumps(add_data), headers=header)
                logger.info(f"RE-ADD result: {res.status_code}")