# Game Management System (GMS)

## Project Overview

Game Management System is an educational software project focused on technical business analysis, REST API design, data modelling, system architecture and backend development.

## Technology Stack

- Python
- FastAPI
- Uvicorn
- SQLite
- Pydantic
- Postman
- Jira
- ArchiMate

## Architecture

Modular monolith with a layered application architecture:

- API Layer
- Service Layer
- Repository Layer
- Database Layer

## Current Functionality

- Retrieve registered games
- Create new games
- Persistent game storage
- Duplicate game name validation

## Local Setup

1. Create a Python virtual environment.
2. Install dependencies from requirements.txt.
3. Use the existing SQLite files in `data/`. For a fresh checkout, create the
   directory and apply `sql/001_init_schema.sql` to each database separately.
   `sql/002_seed_data.sql` adds optional sample games.

### Run DEV and TEST

From the project root, run these commands in separate PowerShell terminals.

| Environment | SQLite file | Local URL |
|---|---|---|
| DEV | `data/gms.db` | `http://127.0.0.1:8000` |
| TEST | `data/gms_test.db` | `http://127.0.0.1:8001` |

**DEV**

```powershell
$env:GMS_ENV = "DEV"
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**TEST**

```powershell
$env:GMS_ENV = "TEST"
$env:GMS_TEST_MODE = "true"
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

Leaving `GMS_ENV` unset selects DEV. Other values, including an empty string,
fail startup. Restart the server after changing either setting. TEST requires
an initialized, separate database. Cleanup is available only in TEST with
`GMS_TEST_MODE=true`. DEV keeps its regular create and list behavior.

### Run API regression tests

For automated regression, start TEST and make Newman available on PATH.

```powershell
python postman/run_regression.py "postman/GMS API Tests.postman_collection.json"
```

The runner checks that port 8001 reports TEST and uses the checked-in TEST
environment. The regression collection checks the target before each request.
The runner rejects skipped requests.

In Postman Desktop, select **Import** and choose the two collection exports
and the **GMS DEV** and **GMS TEST** environment exports from `postman/`.
Use **GMS - API** with **GMS DEV** for ad hoc requests. The existing **GMS – Local**
environment also points to DEV. Use **GMS - API Tests** with **GMS TEST** for
the full regression run or individual requests. Run the full collection in
order so the duplicate-name and cleanup requests can use the generated fixture.
The protection is already included in the exported regression collection.
Keep **Automatically follow redirects** off for regression in Postman settings
and in request-level overrides.

To run the repository's automated isolation checks with the app dependencies
installed, run `python -m unittest discover -s tests -v`. The checks create
their own SQLite fixtures.

## API Documentation

Swagger UI is served at `/docs` and the live OpenAPI contract at `/openapi.json`
in both DEV and TEST. The versioned snapshot is `docs/api/openapi.json`.

### Regenerate and validate the contract

Update the FastAPI route metadata or Pydantic schemas, then run these commands
from the repository root with the app dependencies installed.

```powershell
python -m scripts.export_openapi
python -m unittest discover -s tests -p test_openapi_contract.py -v
```

The export uses FastAPI's schema generation without starting a server or opening
a database. The test compares the parsed snapshot with the generated contract.
For independent OpenAPI 3.1 validation, install `openapi-spec-validator` in a
development environment and run `openapi-spec-validator docs/api/openapi.json`.
Review the snapshot diff with the API changes, including operation IDs, and
keep credentials, sensitive configuration, and environment-specific URLs out
of the published contract.

### Internal TEST cleanup

`DELETE /games/test-data/{game_id}` removes regression fixtures. It requires
TEST with `GMS_TEST_MODE=true`, a matching ID and name, and a name beginning
with `Test Game `. It is excluded from the consumer-facing OpenAPI contract.

## Project Status

Version 0.2.0 – Technical Foundation

Frontend implementation is planned for a future iteration.
