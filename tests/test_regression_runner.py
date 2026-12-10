import io
import json
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest.mock import patch

from postman import run_regression


class RegressionRunnerTests(unittest.TestCase):
    def test_preflight_checks_the_expected_server(self):
        with patch.object(run_regression, "HTTPConnection") as factory:
            connection = factory.return_value
            response = connection.getresponse.return_value
            response.status = 200
            response.getheader.return_value = "TEST"

            run_regression.verify_test_server()

            factory.assert_called_once_with("127.0.0.1", 8001, timeout=5)
            connection.request.assert_called_once_with("GET", "/", headers={"Cache-Control": "no-cache"})
            connection.close.assert_called_once()

    def test_runner_is_not_launched_without_test_identity(self):
        for status, marker in ((200, "DEV"), (200, None), (302, "TEST"), (None, None)):
            with (
                self.subTest(status=status, marker=marker),
                patch.object(run_regression, "HTTPConnection") as factory,
                patch.object(run_regression.subprocess, "run") as newman,
                patch("sys.argv", ["run_regression.py", "collection.json"]),
                redirect_stderr(io.StringIO()),
            ):
                connection = factory.return_value
                response = connection.getresponse.return_value
                response.status = status
                response.getheader.return_value = marker
                if status is None:
                    connection.request.side_effect = TimeoutError("unreachable")

                with self.assertRaises(SystemExit) as error:
                    run_regression.main()

                self.assertEqual(error.exception.code, 1)
                newman.assert_not_called()
                connection.close.assert_called_once()

    def test_guard_runs_before_existing_script_without_duplication(self):
        original = ["pm.environment.set('fixture', 'old behavior');"]
        collection = {"event": [{"listen": "prerequest", "script": {"exec": original.copy()}}]}
        guard = (run_regression.POSTMAN_DIR / "require-test.js").read_text(encoding="utf-8").splitlines()

        run_regression.add_collection_guard(collection)
        run_regression.add_collection_guard(collection)

        self.assertEqual(collection["event"][0]["script"]["exec"], guard + original)

    def test_exported_collection_contains_the_current_guard(self):
        source = run_regression.POSTMAN_DIR / "GMS API Tests.postman_collection.json"
        collection = json.loads(source.read_text(encoding="utf-8"))
        original = json.loads(source.read_text(encoding="utf-8"))

        run_regression.add_collection_guard(collection)

        self.assertEqual(collection, original)
        self.assertFalse(collection["protocolProfileBehavior"]["followRedirects"])

    def test_duplicate_newman_entries_count_as_one_completed_item(self):
        response = {"cursor": {"ref": "item-1"}, "response": {"code": 200}}
        run_regression.verify_collection_responses({
            "executions": [response, response],
            "stats": {"items": {"total": 1}},
        })

    def test_skipped_collection_item_is_reported_as_failure(self):
        def skipped_run(command, **kwargs):
            report_path = Path(command[command.index("--reporter-json-export") + 1])
            probe = {
                "cursor": {"ref": "item-1"},
                "request": {"header": [{"key": "X-GMS-Identity-Probe", "value": "1"}]},
                "response": {"code": 200},
            }
            report_path.write_text(json.dumps({
                "run": {"executions": [probe], "stats": {"items": {"total": 1}}},
            }), encoding="utf-8")
            return subprocess.CompletedProcess(command, 0)

        with tempfile.TemporaryDirectory() as work_dir:
            source = Path(work_dir) / "collection.json"
            source.write_text("{}", encoding="utf-8")
            with (
                patch.object(run_regression, "verify_test_server"),
                patch.object(run_regression.shutil, "which", return_value="newman"),
                patch.object(run_regression.subprocess, "run", side_effect=skipped_run),
                patch("sys.argv", ["run_regression.py", str(source)]),
                redirect_stderr(io.StringIO()),
            ):
                with self.assertRaises(SystemExit) as error:
                    run_regression.main()
            self.assertEqual(error.exception.code, 1)
            self.assertEqual(source.read_text(encoding="utf-8"), "{}")


if __name__ == "__main__":
    unittest.main()
