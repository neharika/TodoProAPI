# TodoPro API

A secure, user-specific TODO management REST API built with FastAPI, SQLAlchemy, and JWT authentication. The application supports user registration, authentication, CRUD operations, filtering, pagination, and sorting.

## Features

- User registration and login
- Secure password hashing using Argon2
- JWT-based authentication
- User-specific TODO management
- Create, read, update, and delete TODOs
- Filter TODOs by completion status
- Create and manage user-owned tags; assign multiple tags to TODOs
- Filter TODOs by all supplied tags and view tag usage counts
- Pagination with configurable limits
- Sorting by creation date, update date, or title
- Automated tests with pytest
- Dockerized deployment using a multi-stage build
- Persistent SQLite database storage using Docker volumes

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Programming language |
| FastAPI | REST API framework |
| SQLAlchemy | ORM and database access |
| SQLite | Development database |
| Pydantic v2 | Request validation and serialization |
| pwdlib / Argon2 | Password hashing |
| PyJWT | JWT authentication |
| Uvicorn | ASGI server |
| pytest | Automated testing |
| uv | Dependency and project management |
| Docker | Application containerization |

## Project Structure

```text
todo-api/
├── src/
│   └── todo_api/
│       ├── __init__.py
│       ├── main.py
│       ├── models.py
│       ├── schemas.py
│       ├── db.py
│       ├── auth.py
│       └── routers/
│           ├── __init__.py
│           ├── auth.py
│           ├── tags.py
│           └── todos.py
├── tests/
├── .dockerignore
├── .gitignore
├── .env
├── Dockerfile
├── pyproject.toml
├── requirements.txt
├── uv.lock
└── README.md
```

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/neharika/TodoProAPI
cd todo-api
```

### 2. Install dependencies

Install uv if it is not already installed:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Synchronize the project dependencies:

```bash
uv sync --extra dev
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your-secure-secret-key
DATABASE_URL=sqlite:///./todo.db
```

Generate a secure secret key with:

```bash
openssl rand -hex 32
```

Use the generated value for `SECRET_KEY`.

Never commit your actual `.env` file or secret key to Git.

### 4. Run the application

```bash
uv run uvicorn todo_api.main:app --reload
```

The API will be available at:

- API: http://localhost:8000
- Swagger documentation: http://localhost:8000/docs
- Health check: http://localhost:8000/health

## API Endpoints


### Authentication

| Method | Endpoint | Description | Success |
|---|---|---|---|
| POST | `/signup` | Register a new user (assignment route) | 201 |
| POST | `/login` | Authenticate and obtain JWT (assignment route) | 200 |
| POST | `/auth/register` | Backward-compatible registration route | 201 |
| POST | `/auth/login` | Backward-compatible login route | 200 |


### TODO Management

All TODO endpoints require JWT Bearer authentication.

| Method | Endpoint | Description | Success |
|---|---|---|---|
| POST | `/todos/` | Create a TODO | 201 |
| GET | `/todos/` | List the authenticated user's TODOs | 200 |
| GET | `/todos/{todo_id}` | Retrieve a TODO | 200 |
| PATCH | `/todos/{todo_id}` | Update a TODO | 200 |
| DELETE | `/todos/{todo_id}` | Delete a TODO | 204 |

### Tag Management

All tag endpoints require JWT Bearer authentication. Tags belong to their creator, and users cannot view or assign another user's tags.

| Method | Endpoint | Description | Success |
|---|---|---|---|
| POST | `/tags/` | Create a tag (name is trimmed and case-insensitively unique per user) | 201 |
| GET | `/tags/` | List the user's tags with `todo_count` | 200 |
| PATCH | `/tags/{tag_id}` | Rename a tag | 200 |
| DELETE | `/tags/{tag_id}` | Delete a tag and its assignments | 204 |
| PUT | `/todos/{todo_id}/tags/{tag_id}` | Assign a tag to a TODO (idempotent) | 200 |
| DELETE | `/todos/{todo_id}/tags/{tag_id}` | Remove a TODO tag assignment | 204 |

TODO responses include a `tags` array. Repeat the `tag` query parameter to match TODOs that have every requested tag:

```bash
curl "http://localhost:8000/todos/?tag=work&tag=urgent" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

See [spec_tags.md](spec_tags.md) for the complete feature requirements.


### Authentication Flow

1. Register using `/signup`.
2. Log in using `/login`.
3. Receive a JWT access token.
4. Include the token in protected requests using:


```text
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Access tokens expire after 30 minutes.

## API Examples

### 1. Register a user

```bash
curl -X POST http://localhost:8000/signup \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepass123"
  }'
```

### 2. Login

```bash
curl -X POST http://localhost:8000/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepass123"
  }'
```

The response contains:

```json
{
  "access_token": "YOUR_ACCESS_TOKEN",
  "token_type": "bearer"
}
```

### 3. Create a TODO

```bash
curl -X POST http://localhost:8000/todos/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Complete API project",
    "description": "Finish Docker and documentation"
  }'
```

### 4. List TODOs

```bash
curl http://localhost:8000/todos/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 5. Filter TODOs

```bash
curl "http://localhost:8000/todos/?completed=false" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 6. Pagination

```bash
curl "http://localhost:8000/todos/?skip=0&limit=10" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 7. Sorting

```bash
curl "http://localhost:8000/todos/?sort_by=title&sort_order=asc" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

Supported sorting fields:

- `created_at`
- `updated_at`
- `title`

Supported sorting orders: `asc` and `desc`.

### 8. Retrieve a TODO

```bash
curl http://localhost:8000/todos/1 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 9. Update a TODO

```bash
curl -X PATCH http://localhost:8000/todos/1 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "completed": true
  }'
```

### 10. Delete a TODO

```bash
curl -X DELETE http://localhost:8000/todos/1 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Data Security

- Passwords are hashed using Argon2 before storage.
- JWT access tokens use the HS256 signing algorithm.
- Protected endpoints require valid authentication.
- Every TODO query is scoped to the authenticated user's ID.
- Users cannot retrieve, update, or delete another user's TODOs.
- Unauthorized or invalid access returns appropriate HTTP errors.

## Running Tests

Run the complete test suite:

```bash
uv run pytest -v
```

Generate a coverage report:

```bash
uv run pytest --cov=todo_api --cov-report=term-missing
```

The project test suite has 29 passing tests, including tag CRUD, filtering, assignment, validation, and ownership coverage. The existing coverage evidence predates the tag feature and should be regenerated before citing a current coverage percentage.

## Docker Deployment

### 1. Build the image

```bash
docker build -t todopro-api:1.0 .
```

### 2. Create a persistent volume

```bash
docker volume create todopro-data
```

### 3. Configure the secret

```bash
export SECRET_KEY=$(openssl rand -hex 32)
```

### 4. Run the container

```bash
docker run -d \
  --name todopro-container \
  -p 8000:8000 \
  -e SECRET_KEY="$SECRET_KEY" \
  -v todopro-data:/app/data \
  todopro-api:1.0
```

### 5. Verify the container

```bash
docker ps
```

Check application health:

```bash
curl http://localhost:8000/health
```

Expected response:

```json
{
  "status": "healthy"
}
```

### 6. Stop and restart

```bash
docker stop todopro-container
docker start todopro-container
```

The named Docker volume preserves SQLite data across container restarts.

## Future Improvements

- PostgreSQL integration for production deployments
- Alembic database migrations
- Docker Compose configuration
- Refresh-token and token-revocation support
- CI/CD automation
- Rate limiting and additional security controls

## Author

Developed as a backend engineering portfolio project to demonstrate REST API development, authentication, database integration, automated testing, and Docker containerization.
