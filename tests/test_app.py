"""Tests for the example API, run against a real socket on an ephemeral port.

    python3 -m unittest discover -s tests -v

Standard library only — same constraint as the app itself.
"""

import json
import sys
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "api"))

from app import make_server  # noqa: E402


class ExampleApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = make_server("127.0.0.1", 0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()

    def get(self, path: str):
        with urllib.request.urlopen(
            f"http://127.0.0.1:{self.port}{path}", timeout=5
        ) as response:
            return response.status, json.loads(response.read().decode("utf-8"))

    def test_health_returns_ok(self) -> None:
        status, body = self.get("/health")
        self.assertEqual(status, 200)
        self.assertEqual(body, {"status": "ok"})

    def test_root_and_hello(self) -> None:
        self.assertEqual(self.get("/")[1]["service"], "example-api")
        self.assertIn("hello", self.get("/api/hello")[1]["message"])

    def test_unknown_path_is_404_json(self) -> None:
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self.get("/nope")
        self.assertEqual(ctx.exception.code, 404)
        body = json.loads(ctx.exception.read().decode("utf-8"))
        self.assertEqual(body["error"], "not found")


if __name__ == "__main__":
    unittest.main()
