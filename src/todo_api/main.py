
from fastapi import FastAPI
from todo_api.db import engine
from todo_api.models import Base
from todo_api.routers import auth, tags, todos

app = FastAPI(
    title="TodoPro API",
    description="A secure, user-specific TODO management API",
    version="1.0.0",
)

Base.metadata.create_all(bind=engine)

# Register application routers.
app.include_router(auth.router)
app.include_router(todos.router)
app.include_router(tags.router)


@app.get("/health")
def health_check() -> dict[str, str]:
    """Check whether the API is running."""
    return {"status": "healthy"}
