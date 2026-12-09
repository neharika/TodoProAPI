
from fastapi import APIRouter, Depends, HTTPException,Query, Response, status
from sqlalchemy.orm import Session
from typing import Literal

from sqlalchemy import asc, desc

from todo_api.auth import get_current_user
from todo_api.db import get_db
from todo_api.models import Todo, User
from todo_api.schemas import TodoCreate, TodoUpdate, TodoResponse

router = APIRouter(
    prefix="/todos",
    tags=["TODOs"],
)


@router.post(
    "/",
    response_model=TodoResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_todo(
    todo_data: TodoCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a TODO for the authenticated user."""

    new_todo = Todo(
        title=todo_data.title,
        description=todo_data.description,
        owner_id=current_user.id,
    )

    db.add(new_todo)
    db.commit()
    db.refresh(new_todo)

    return new_todo


@router.get("/", response_model=list[TodoResponse])
def list_todos(
    completed: bool | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    sort_by: Literal["created_at", "updated_at", "title"] = "created_at",
    sort_order: Literal["asc", "desc"] = "desc",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List TODOs belonging to the authenticated user."""

    query = db.query(Todo).filter(
        Todo.owner_id == current_user.id
    )

    if completed is not None:
        query = query.filter(Todo.completed == completed)

    sort_column = getattr(Todo, sort_by)

    ordering = (
        asc(sort_column)
        if sort_order == "asc"
        else desc(sort_column)
    )

    todos = (
        query
        .order_by(ordering)
        .offset(skip)
        .limit(limit)
        .all()
    )

    return todos

@router.get("/{todo_id}", response_model=TodoResponse)
def get_todo(
    todo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get one TODO belonging to the authenticated user."""

    todo = (
        db.query(Todo)
        .filter(
            Todo.id == todo_id,
            Todo.owner_id == current_user.id,
        )
        .first()
    )

    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="TODO not found",
        )

    return todo

@router.patch("/{todo_id}", response_model=TodoResponse)
def update_todo(
    todo_id: int,
    todo_data: TodoUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update a TODO belonging to the authenticated user."""

    todo = (
        db.query(Todo)
        .filter(
            Todo.id == todo_id,
            Todo.owner_id == current_user.id,
        )
        .first()
    )

    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="TODO not found",
        )

    update_data = todo_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(todo, field, value)

    db.commit()
    db.refresh(todo)

    return todo

@router.delete(
    "/{todo_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_todo(
    todo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a TODO belonging to the authenticated user."""

    todo = (
        db.query(Todo)
        .filter(
            Todo.id == todo_id,
            Todo.owner_id == current_user.id,
        )
        .first()
    )

    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="TODO not found",
        )

    db.delete(todo)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)