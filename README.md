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
3. Initialize the SQLite database using the SQL scripts in the sql directory.
4. Start the application from the project root using:

`python -m uvicorn app.main:app --reload`

## API Documentation

- Swagger UI: http://127.0.0.1:8000/docs
- OpenAPI: http://127.0.0.1:8000/openapi.json

## Project Status

Version 0.2.0 – Technical Foundation

Frontend implementation is planned for a future iteration.