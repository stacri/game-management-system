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

### Branching Strategy

- `main`: stable and accepted application releases.
- `develop`: integration branch for the upcoming release.
- `feature/GMS-XXX-description`: implementation of individual requirements.
- `fix/GMS-XXX-description`: bug fixes.
- `chore/GMS-XXX-description`: technical and maintenance tasks.

### Development Rules

- Create new feature, fix and chore branches from `develop`.
- Never implement requirements directly in `main` or `develop`.
- Include the Jira work item key in branch names and commit messages.
- Do not commit or push changes without explicit approval.
- Do not merge branches without explicit approval.
- Never force-push or rewrite shared Git history.
- Submit completed implementations for human review.
- Feature branches are merged into `develop` after approval.
- The `develop` branch is merged into `main` only as part of an approved release.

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

## Development Workflow

- Inspect the relevant existing implementation before making changes.
- For complex requirements, prepare an implementation plan and wait for approval.
- Implement approved changes directly in the assigned working directory.
- Do not require approval for every individual file edit within the approved scope.
- Do not modify unrelated functionality.
- Do not create commits, push branches or merge changes unless explicitly authorized.

## Local Development Environment

- Operating system: Windows.
- IDE: PyCharm.
- Shell: PowerShell.
- Python virtual environment: .venv.
- Prefer the existing project interpreter: .venv/Scripts/python.exe.
- Application entry point: app.main:app.
- Development server port: 8000.
- Do not install additional dependencies without approval.

## Data Protection

- Preserve existing development database records.
- Never reset or delete the development database.
- Use isolated temporary databases for automated tests.
- Report database schema changes before implementation.
- Do not modify environment-specific credentials or configuration without approval.

## Review and Handover

After implementation, provide:

- Requirement coverage.
- Changed files and their purpose.
- Important implementation decisions.
- API and database impact.
- Tests executed and their results.
- Tests that could not be executed.
- Remaining risks and limitations.

Leave all implementation changes available for human review.

Report inconsistencies between these sources instead of resolving them through undocumented assumptions.