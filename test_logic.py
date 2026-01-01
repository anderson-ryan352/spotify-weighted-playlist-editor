import unittest
from track import Track

class TestSpotifyLogic(unittest.TestCase):
    def test_track_uri_creation(self):
        # Arrange
        test_track = Track("Stairway to Heaven", "57v4U6oD0vE0J0zU", "Led Zeppelin")
        
        # Act
        uri = test_track.create_spotify_uri()
        
        # Assert
        self.assertEqual(uri, "spotify:track:57v4U6oD0vE0J0zU")

if __name__ == '__main__':
    unittest.main()