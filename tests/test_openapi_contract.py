import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from pydantic import TypeAdapter

from app.main import app
from app.schemas.game import Game, GameCreate


ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "docs" / "api" / "openapi.json"


class OpenAPIContractTests(unittest.TestCase):
    def test_snapshot_matches_application(self):
        snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        self.assertEqual(
            snapshot,
            app.openapi(),
            "OpenAPI snapshot differs. Run python -m scripts.export_openapi.",
        )

    def test_export_is_repeatable_without_valid_environment_or_database(self):
        environment = {**os.environ, "GMS_ENV": "invalid-for-startup"}
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "openapi.json"
            command = [
                sys.executable, "-B", "-m", "scripts.export_openapi", "--output", str(output),
            ]
            subprocess.run(command, cwd=ROOT, env=environment, check=True, timeout=30)
            first = output.read_bytes()
            subprocess.run(command, cwd=ROOT, env=environment, check=True, timeout=30)
            self.assertEqual(first, output.read_bytes())
            self.assertEqual(json.loads(first), json.loads(SNAPSHOT.read_text(encoding="utf-8")))

    def test_public_operations_and_metadata(self):
        spec = app.openapi()
        self.assertEqual(spec["openapi"], "3.1.0")
        self.assertEqual(spec["info"]["version"], "0.2.0")
        self.assertTrue(spec["info"]["description"].strip())
        self.assertNotIn("servers", spec)
        paths = spec["paths"]
        self.assertEqual(set(paths), {"/", "/games"})
        self.assertEqual(set(paths["/"]), {"get"})
        self.assertEqual(set(paths["/games"]), {"get", "post"})

        for path, method, operation_id, statuses in (
            ("/", "get", "getSystemStatus", {"200"}),
            ("/games", "get", "getGames", {"200"}),
            ("/games", "post", "createGame", {"201", "409", "422"}),
        ):
            with self.subTest(operation=operation_id):
                operation = paths[path][method]
                self.assertEqual(operation["operationId"], operation_id)
                self.assertTrue(operation["summary"].strip())
                self.assertTrue(operation["description"].strip())
                self.assertEqual(set(operation["responses"]), statuses)
                for response in operation["responses"].values():
                    self.assertTrue(response["description"].strip())
                self.assertNotIn("servers", operation)

    def test_games_schemas_and_examples(self):
        spec = app.openapi()
        games = spec["paths"]["/games"]
        list_response = games["get"]["responses"]["200"]["content"]["application/json"]
        self.assertEqual(list_response["schema"]["type"], "array")
        self.assertEqual(list_response["schema"]["items"]["$ref"], "#/components/schemas/Game")
        TypeAdapter(list[Game]).validate_python(list_response["example"], strict=True)

        create = games["post"]
        self.assertTrue(create["requestBody"]["required"])
        request = create["requestBody"]["content"]["application/json"]
        self.assertEqual(request["schema"]["$ref"], "#/components/schemas/GameCreate")
        self.assertTrue(request["examples"])
        for example in request["examples"].values():
            GameCreate.model_validate(example["value"], strict=True)
        created = create["responses"]["201"]["content"]["application/json"]
        self.assertEqual(created["schema"]["$ref"], "#/components/schemas/Game")
        Game.model_validate(created["example"], strict=True)

        schemas = spec["components"]["schemas"]
        self.assertEqual(schemas["GameCreate"]["required"], ["name"])
        self.assertEqual(set(schemas["Game"]["required"]), {"name", "id"})
        self.assertEqual(schemas["Game"]["properties"]["id"]["type"], "integer")
        for model in ("GameCreate", "Game"):
            properties = schemas[model]["properties"]
            self.assertEqual(properties["name"]["type"], "string")
            self.assertEqual(properties["name"]["minLength"], 1)
            self.assertEqual(properties["name"]["maxLength"], 100)
            self.assertEqual(properties["active"]["type"], "boolean")
            self.assertIs(properties["active"]["default"], True)

        for status, schema_name in (("409", "ErrorResponse"), ("422", "HTTPValidationError")):
            response = create["responses"][status]["content"]["application/json"]
            self.assertEqual(response["schema"]["$ref"], f"#/components/schemas/{schema_name}")
        self.assertEqual(schemas["ErrorResponse"]["required"], ["detail"])
        self.assertEqual(schemas["ErrorResponse"]["properties"]["detail"]["type"], "string")
        detail = schemas["HTTPValidationError"]["properties"]["detail"]
        self.assertEqual(detail["items"]["$ref"], "#/components/schemas/ValidationError")

    def test_system_schema_and_headers(self):
        spec = app.openapi()
        response = spec["paths"]["/"]["get"]["responses"]["200"]
        content = response["content"]["application/json"]
        self.assertEqual(content["schema"]["$ref"], "#/components/schemas/SystemStatus")
        schema = spec["components"]["schemas"]["SystemStatus"]
        self.assertEqual(schema["required"], ["message"])
        self.assertEqual(schema["properties"]["message"]["type"], "string")
        headers = response["headers"]
        self.assertEqual(set(headers), {"X-GMS-Environment", "X-GMS-Environment-Origin", "Cache-Control"})
        for definition in headers.values():
            self.assertTrue(definition["description"].strip())
            self.assertEqual(definition["schema"]["type"], "string")
        self.assertEqual(headers["X-GMS-Environment"]["schema"]["enum"], ["DEV", "TEST"])
        self.assertEqual(headers["Cache-Control"]["schema"]["enum"], ["no-store"])
