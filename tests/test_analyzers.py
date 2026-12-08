import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import unittest

from musiccli.analyzers.analyzer import Playlist
from musiccli.factories.transformers import create_genre_filter


class TestPlaylist(unittest.TestCase):
    def setUp(self):
        self.tracks = [
            {"title": "One", "genre": "rock", "duration": 100, "bpm": 120},
            {"title": "Two", "genre": "pop", "duration": 110, "bpm": 110},
        ]

    def test_filter_and_history(self):
        playlist = Playlist(self.tracks)
        playlist(create_genre_filter("rock"))
        self.assertEqual(len(playlist), 1)
        self.assertEqual(playlist.history(), ["filter_by_genre"])

    def test_history_returns_copy(self):
        playlist = Playlist(self.tracks)
        history = playlist.history()
        history.append("fake")
        self.assertEqual(playlist.history(), [])

    def test_string_representation(self):
        self.assertIn("Playlist (2 треков)", str(Playlist(self.tracks)))


if __name__ == "__main__":
    unittest.main()
