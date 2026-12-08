import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import unittest

from musiccli.pipeline.processor import MusicPipeline
from musiccli.factories.transformers import create_genre_filter, create_duration_filter


class TestMusicPipeline(unittest.TestCase):
    def test_process(self):
        tracks = [
            {"title": "A", "genre": "rock", "duration": 100, "bpm": 120},
            {"title": "B", "genre": "pop", "duration": 200, "bpm": 100},
        ]
        pipeline = MusicPipeline([create_genre_filter("rock"), create_duration_filter(150)])
        result = pipeline.process(tracks)
        self.assertEqual([x["title"] for x in result], ["A"])

    def test_length_and_iteration(self):
        filters = [create_genre_filter("rock"), create_duration_filter(150)]
        pipeline = MusicPipeline(filters)
        self.assertEqual(len(pipeline), 2)
        self.assertEqual(list(pipeline), filters)


if __name__ == "__main__":
    unittest.main()
