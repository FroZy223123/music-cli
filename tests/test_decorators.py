import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import unittest

from musiccli.decorators.tools import count_calls, retry


class TestDecorators(unittest.TestCase):
    def test_count_calls(self):
        @count_calls
        def add(a, b):
            return a + b
        self.assertEqual(add(2, 3), 5)
        self.assertEqual(add.call_count, 1)

    def test_retry_success_after_failure(self):
        attempts = {"count": 0}

        @retry(times=3)
        def sometimes_fails():
            attempts["count"] += 1
            if attempts["count"] < 2:
                raise RuntimeError("temporary")
            return "ok"

        self.assertEqual(sometimes_fails(), "ok")
        self.assertEqual(attempts["count"], 2)

    def test_retry_raises_last_error(self):
        @retry(times=2)
        def always_fails():
            raise ValueError("failure")
        with self.assertRaisesRegex(ValueError, "failure"):
            always_fails()

    def test_retry_invalid_count(self):
        with self.assertRaises(ValueError):
            retry(0)


if __name__ == "__main__":
    unittest.main()
