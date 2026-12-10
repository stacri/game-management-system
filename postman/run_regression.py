import argparse
import json
import shutil
import subprocess
from http.client import HTTPConnection, HTTPException
from pathlib import Path
from tempfile import TemporaryDirectory


POSTMAN_DIR = Path(__file__).resolve().parent


def verify_test_server():
    connection = HTTPConnection("127.0.0.1", 8001, timeout=5)
    try:
        connection.request("GET", "/", headers={"Cache-Control": "no-cache"})
        response = connection.getresponse()
        if response.status != 200 or response.getheader("X-GMS-Environment") != "TEST":
            raise RuntimeError("The server on port 8001 did not confirm TEST.")
    finally:
        connection.close()


def add_collection_guard(collection):
    guard = (POSTMAN_DIR / "require-test.js").read_text(encoding="utf-8").splitlines()
    events = collection.setdefault("event", [])
    for event in events:
        if event["listen"] == "prerequest" and not event.get("disabled"):
            script = event["script"]
            lines = script.get("exec", [])
            if isinstance(lines, str):
                lines = lines.splitlines()
            if lines[:len(guard)] != guard:
                script["exec"] = guard + lines
            return
    events.insert(0, {"listen": "prerequest", "script": {"type": "text/javascript", "exec": guard}})


def verify_collection_responses(run):
    completed = set()
    for execution in run["executions"]:
        headers = (execution.get("request") or {}).get("header", [])
        if any(header["key"].lower() == "x-gms-identity-probe" for header in headers):
            continue
        if execution.get("response"):
            # Newman can list the final item response twice when its script sends a probe.
            completed.add(execution["cursor"]["ref"])

    if not completed or len(completed) != run["stats"]["items"]["total"]:
        raise RuntimeError("Regression run did not receive responses for all executed items.")


def main():
    parser = argparse.ArgumentParser(description="Run an exported GMS regression collection against TEST.")
    parser.add_argument("collection", type=Path)
    args = parser.parse_args()

    try:
        verify_test_server()
        runner = shutil.which("newman")
        if not runner:
            raise RuntimeError("Newman was not found on PATH.")
        collection = json.loads(args.collection.read_text(encoding="utf-8-sig"))
        add_collection_guard(collection)

        with TemporaryDirectory() as work_dir:
            guarded = Path(work_dir) / "collection.json"
            report = Path(work_dir) / "report.json"
            guarded.write_text(json.dumps(collection), encoding="utf-8")
            result = subprocess.run([
                runner, "run", str(guarded),
                "--environment", str(POSTMAN_DIR / "GMS TEST.postman_environment.json"),
                "--ignore-redirects", "--timeout-request", "5000",
                "--reporters", "cli,json", "--reporter-json-export", str(report),
            ], check=False)
            if result.returncode:
                return result.returncode
            verify_collection_responses(json.loads(report.read_text(encoding="utf-8"))["run"])
    except (HTTPException, KeyError, OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"GMS regression run blocked: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
