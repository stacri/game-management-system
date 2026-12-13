import json
import os
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import closing
from http.client import HTTPConnection
from pathlib import Path
from urllib.parse import urlencode


ROOT = Path(__file__).resolve().parents[1]
SCHEMA = (ROOT / "sql" / "001_init_schema.sql").read_text(encoding="utf-8")
SERVER = """
import sys
from threading import Thread

import uvicorn

server = uvicorn.Server(uvicorn.Config(
    "app.main:app", host="127.0.0.1", port=int(sys.argv[1]), lifespan="on"
))

def stop_on_eof():
    sys.stdin.buffer.read()
    server.should_exit = True

Thread(target=stop_on_eof, daemon=True).start()
server.run()
sys.exit(0 if server.started else 1)
"""


class EnvironmentIsolationTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name)
        shutil.copytree(ROOT / "app", self.root / "app", ignore=shutil.ignore_patterns("__pycache__"))
        data_dir = self.root / "data"
        data_dir.mkdir()
        self.dev = data_dir / "gms.db"
        self.test = data_dir / "gms_test.db"
        for path, name in ((self.dev, "DEV fixture"), (self.test, "TEST fixture")):
            with closing(sqlite3.connect(path)) as connection, connection:
                connection.executescript(SCHEMA)
                connection.execute("INSERT INTO games (name) VALUES (?)", (name,))

    def environment(self, mode, cleanup):
        environment = os.environ.copy()
        environment.pop("GMS_ENV", None)
        environment.pop("GMS_TEST_MODE", None)
        if mode is not None:
            environment["GMS_ENV"] = mode
        if cleanup:
            environment["GMS_TEST_MODE"] = "true"
        return environment

    def free_port(self):
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            return listener.getsockname()[1]

    def request(self, port, path, method="GET", body=None, *, decode_json=True):
        connection = HTTPConnection("127.0.0.1", port, timeout=1)
        try:
            connection.request(
                method, path, body=json.dumps(body) if body is not None else None,
                headers={"Content-Type": "application/json"},
            )
            response = connection.getresponse()
            payload = response.read()
            body = json.loads(payload) if decode_json and payload else payload or None
            return response.status, response.headers, body
        finally:
            connection.close()

    def launch_server(self, mode, cleanup):
        port = self.free_port()
        log_path = self.root / f"server-{port}.log"
        with log_path.open("w") as log:
            process = subprocess.Popen(
                [sys.executable, "-B", "-c", SERVER, str(port)], cwd=self.root,
                env=self.environment(mode, cleanup), stdin=subprocess.PIPE, stdout=log,
                stderr=subprocess.STDOUT,
            )
        self.addCleanup(self.stop_server, process)
        return port, process, log_path

    def start_server(self, mode=None, cleanup=False):
        port, process, log_path = self.launch_server(mode, cleanup)
        deadline = time.monotonic() + 10
        while process.poll() is None and time.monotonic() < deadline:
            try:
                if self.request(port, "/")[0] == 200:
                    return port
            except OSError:
                time.sleep(0.05)
        self.fail(log_path.read_text(encoding="utf-8", errors="replace"))

    def stop_server(self, process):
        process.stdin.close()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)

    def assert_startup_fails(self, mode, message):
        _, process, log_path = self.launch_server(mode, False)
        try:
            self.assertNotEqual(process.wait(timeout=10), 0)
        except subprocess.TimeoutExpired:
            self.fail(log_path.read_text(encoding="utf-8", errors="replace"))
        self.assertIn(message, log_path.read_text(encoding="utf-8", errors="replace"))

    def test_default_dev_and_explicit_test_are_isolated(self):
        dev_before = self.dev.read_bytes()
        dev = self.start_server(cleanup=True)
        test = self.start_server("TEST", cleanup=True)
        for port, mode in ((dev, "DEV"), (test, "TEST")):
            status, headers, body = self.request(port, "/")
            self.assertEqual(status, 200)
            self.assertEqual(headers["X-GMS-Environment"], mode)
            self.assertEqual(body, {"message": "Game Management System is running"})
            self.assertEqual(self.request(port, "/games")[2], [
                {"id": 1, "name": f"{mode} fixture", "active": True},
            ])

        name = "Test Game isolation"
        status, _, game = self.request(test, "/games", "POST", {"name": name})
        self.assertEqual(status, 201)
        self.assertEqual(game, {"id": 2, "name": name, "active": True})
        self.assertEqual(self.request(test, "/games", "POST", {"name": name})[0], 409)
        self.assertEqual(self.request(test, "/games", "POST", {"name": ""})[0], 422)
        self.assertEqual([row["name"] for row in self.request(dev, "/games")[2]], ["DEV fixture"])

        cleanup_url = "/games/test-data/2?" + urlencode({"name": name})
        self.assertEqual(self.request(dev, cleanup_url, "DELETE")[2], {"detail": "Not found"})
        invalid_name = "/games/test-data/2?" + urlencode({"name": "DEV fixture"})
        self.assertEqual(self.request(test, invalid_name, "DELETE")[0], 403)
        unmatched_name = "/games/test-data/2?" + urlencode({"name": "Test Game mismatch"})
        self.assertEqual(self.request(test, unmatched_name, "DELETE")[0], 404)
        status, _, body = self.request(test, cleanup_url, "DELETE")
        self.assertEqual(status, 204)
        self.assertIsNone(body)
        self.assertEqual(self.request(test, cleanup_url, "DELETE")[0], 404)
        self.assertEqual(self.dev.read_bytes(), dev_before)

    def test_explicit_dev_creates_in_dev_fixture(self):
        test_before = self.test.read_bytes()
        dev = self.start_server("DEV")
        status, _, game = self.request(dev, "/games", "POST", {"name": "DEV create", "active": False})
        self.assertEqual(status, 201)
        self.assertFalse(game["active"])
        self.assertIn(game, self.request(dev, "/games")[2])
        self.assertEqual(self.test.read_bytes(), test_before)

    def test_public_openapi_and_swagger_ui_in_dev_and_test(self):
        snapshot = (ROOT / "docs" / "api" / "openapi.json").read_text(encoding="utf-8")
        expected = json.loads(snapshot)
        for mode in ("DEV", "TEST"):
            with self.subTest(mode=mode):
                port = self.start_server(mode, cleanup=True)
                status, headers, body = self.request(port, "/docs", decode_json=False)
                self.assertEqual(status, 200)
                self.assertIn("text/html", headers["Content-Type"])
                self.assertIn(b"Swagger UI", body)
                self.assertIn(b"/openapi.json", body)
                status, _, spec = self.request(port, "/openapi.json")
                self.assertEqual(status, 200)
                self.assertEqual(spec, expected)

                status, headers, body = self.request(port, "/")
                self.assertEqual(status, 200)
                self.assertEqual(body, {"message": "Game Management System is running"})
                self.assertEqual(headers["X-GMS-Environment"], mode)
                self.assertEqual(headers["X-GMS-Environment-Origin"], f"http://127.0.0.1:{port}")
                self.assertEqual(headers["Cache-Control"], "no-store")

    def test_game_creation_name_boundaries_and_conflict_body(self):
        test = self.start_server("TEST")
        for length in (0, 101):
            with self.subTest(length=length):
                status, _, body = self.request(test, "/games", "POST", {"name": "a" * length})
                self.assertEqual(status, 422)
                self.assertEqual(body["detail"][0]["loc"], ["body", "name"])
        for length in (1, 100):
            with self.subTest(length=length):
                name = "b" * length
                status, _, body = self.request(test, "/games", "POST", {"name": name, "active": False})
                self.assertEqual(status, 201)
                self.assertEqual(body["name"], name)
                self.assertIs(body["active"], False)
        status, _, body = self.request(test, "/games", "POST", {"name": "b"})
        self.assertEqual(status, 409)
        self.assertEqual(body, {"detail": "Game name already exists"})

    def test_test_cleanup_requires_opt_in(self):
        test = self.start_server("TEST")
        cleanup_url = "/games/test-data/1?" + urlencode({"name": "Test Game disabled"})
        self.assertEqual(self.request(test, cleanup_url, "DELETE")[2], {"detail": "Not found"})

    def test_unsupported_and_empty_environment_prevent_startup(self):
        for mode in ("", "QA", "test"):
            with self.subTest(mode=mode):
                self.assert_startup_fails(mode, "Unsupported GMS_ENV")

    def test_missing_test_database_prevents_startup_without_creating_file(self):
        self.test.unlink()
        self.assert_startup_fails("TEST", "TEST database is missing")
        self.assertFalse(self.test.exists())

    def test_uninitialized_test_database_prevents_startup(self):
        self.test.write_bytes(b"")
        self.assert_startup_fails("TEST", "TEST database is unavailable or uninitialized")

    def test_aliased_test_database_prevents_startup(self):
        self.test.unlink()
        os.link(self.dev, self.test)
        self.assert_startup_fails("TEST", "TEST and DEV must use separate database files")


if __name__ == "__main__":
    unittest.main()
