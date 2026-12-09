# GMS – Agent Instructions

## Project Objective

Game Management System is an educational software project focused on technical system analysis, solution design, API design, data modelling and AI-assisted development.

## Technology Stack

- Python
- FastAPI
- Pydantic
- SQLite
- Postman
- Git and GitHub

## Architecture

Maintain the existing layered architecture:

- Routers: HTTP communication and API endpoints.
- Schemas: Request and response data models.
- Services: Business and application logic.
- Repositories: Database operations.
- Database: Connection management and persistence.

Do not introduce unnecessary architectural complexity.

## Implementation Rules

- Implement only the approved requirement.
- Preserve existing API functionality and backward compatibility unless explicitly instructed otherwise.
- Do not invent missing business rules.
- Report ambiguities and conflicting requirements.
- Use parameterized SQL queries.
- Keep database changes in versioned SQL scripts.
- Avoid unnecessary external dependencies.
- Do not introduce frontend functionality unless requested.

## Testing

- Preserve existing regression tests.
- Add tests covering new functionality and acceptance criteria.
- Include relevant negative and boundary scenarios.
- Use isolated test data.
- Do not modify or delete existing development data.
- Report tests that could not be executed.

## Version Control

- Use a dedicated branch for each requirement.
- Include the Jira work item key in branch names and commit messages.
- Do not merge directly into main.
- Do not push changes without explicit approval.

## Implementation Output

After implementation, provide:

1. Summary of implemented changes.
2. List of affected files.
3. Database changes.
4. API contract changes.
5. Test results.
6. Known limitations and unresolved questions.

## Sources of Truth

- Approved requirement specification
- OpenAPI specification
- Data model
- Architecture documentation

Report inconsistencies between these sources instead of resolving them through undocumented assumptions.