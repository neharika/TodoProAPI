from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from todo_api.auth import get_current_user
from todo_api.db import get_db
from todo_api.models import Tag, User
from todo_api.schemas import TagCreate, TagResponse, TagUpdate

router = APIRouter(prefix="/tags", tags=["Tags"])


def response_for(tag: Tag) -> dict[str, int | str]:
    return {"id": tag.id, "name": tag.name, "todo_count": len(tag.todos)}


@router.post("/", response_model=TagResponse, status_code=status.HTTP_201_CREATED)
def create_tag(
    tag_data: TagCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tag = Tag(
        name=tag_data.name,
        normalized_name=tag_data.name.casefold(),
        owner_id=current_user.id,
    )
    db.add(tag)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="A tag with this name already exists")
    db.refresh(tag)
    return response_for(tag)


@router.get("/", response_model=list[TagResponse])
def list_tags(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tags = (
        db.query(Tag)
        .filter(Tag.owner_id == current_user.id)
        .order_by(Tag.normalized_name)
        .all()
    )
    return [response_for(tag) for tag in tags]


@router.patch("/{tag_id}", response_model=TagResponse)
def update_tag(
    tag_id: int,
    tag_data: TagUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tag = db.query(Tag).filter(Tag.id == tag_id, Tag.owner_id == current_user.id).first()
    if tag is None:
        raise HTTPException(status_code=404, detail="Tag not found")
    tag.name = tag_data.name
    tag.normalized_name = tag_data.name.casefold()
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="A tag with this name already exists")
    db.refresh(tag)
    return response_for(tag)


@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tag(
    tag_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tag = db.query(Tag).filter(Tag.id == tag_id, Tag.owner_id == current_user.id).first()
    if tag is None:
        raise HTTPException(status_code=404, detail="Tag not found")
    # Removing the tag also removes its association rows through the ORM relationship.
    tag.todos.clear()
    db.delete(tag)
    db.commit()
    return None
