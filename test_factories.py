import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import unittest

from musiccli.factories.transformers import (
    create_bpm_filter, create_duration_filter, create_genre_filter, create_pipeline
)

TRACKS = [
    {"title": "A", "genre": "rock", "duration": 180, "bpm": 120},
    {"title": "B", "genre": "pop", "duration": 240, "bpm": 100},
    {"title": "C", "genre": "rock", "duration": 150, "bpm": 140},
]


class TestFactories(unittest.TestCase):
    def test_genre_filter(self):
        self.assertEqual([x["title"] for x in create_genre_filter("rock")(TRACKS)], ["A", "C"])

    def test_duration_filter(self):
        self.assertEqual([x["title"] for x in create_duration_filter(180)(TRACKS)], ["A", "C"])

    def test_bpm_filter_inclusive(self):
        self.assertEqual([x["title"] for x in create_bpm_filter(120, 140)(TRACKS)], ["A", "C"])

    def test_pipeline_order(self):
        result = create_pipeline([create_genre_filter("rock"), create_duration_filter(160)])(TRACKS)
        self.assertEqual([x["title"] for x in result], ["C"])

    def test_empty_pipeline(self):
        self.assertEqual(create_pipeline([])(TRACKS), TRACKS)


if __name__ == "__main__":
    unittest.main()
