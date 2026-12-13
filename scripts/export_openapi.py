import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from app.main import app


SNAPSHOT = Path(__file__).resolve().parents[1] / "docs" / "api" / "openapi.json"


def main():
    parser = argparse.ArgumentParser(description="Export the GMS OpenAPI contract.")
    parser.add_argument("--output", type=Path, default=SNAPSHOT, help="Override the snapshot path.")
    args = parser.parse_args()
    contract = json.dumps(app.openapi(), ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    with TemporaryDirectory(dir=args.output.parent) as directory:
        snapshot = Path(directory) / args.output.name
        snapshot.write_text(contract, encoding="utf-8", newline="\n")
        snapshot.replace(args.output)


if __name__ == "__main__":
    main()
