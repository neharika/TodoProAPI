
# TodoPro API

## Project Objective
Build a production-grade REST API for managing personal TODO tasks.

## Stack
- Python 3.13
- FastAPI
- SQLAlchemy 2.x
- Pydantic v2
- SQLite for development
- PostgreSQL-ready architecture
- JWT authentication
- Pytest and FastAPI TestClient
- Docker

## Architecture
- Use src/ layout.
- Separate models.py (SQLAlchemy).
- Separate schemas.py (Pydantic).
- Separate db.py (database configuration).
- Separate auth.py (authentication and JWT).
- Separate routers for authentication and todos.

## Conventions
- Type hints on all functions.
- Use Pydantic v2 syntax.
- Use Depends(get_current_user) for protected endpoints.
- Hash passwords securely.
- Never store plaintext passwords.
- Users can access only their own todos.
- Use environment variables for secrets and configuration.
- Keep database operations separate from API routing where appropriate.

## Testing
- Use pytest and TestClient.
- Test authentication, CRUD, ownership and validation.
- Target minimum 80% code coverage.

## Style
- Write readable, modular Python.
- Add meaningful error handling.
- Use structlog for application logging.
- Review generated code before accepting it.
- Do not introduce unnecessary dependencies.
