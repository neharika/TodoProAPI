# Feature spec: User-owned TODO tags

## User stories
- As a user, I can create, rename, list, and delete reusable tags.
- As a user, I can assign multiple of my tags to my TODOs and remove assignments.
- As a user, I can filter my TODO list by one or more tags.
- As a user, I can see my assigned tags and tag usage counts.

## Data model
- `Tag`: id, owner_id, name, normalized_name, created_at.
- `TodoTag`: TODO/tag many-to-many association with unique `(todo_id, tag_id)`.
- Tag names are trimmed, 1–40 characters, and unique per user without case sensitivity.
- A tag is visible only to its owner. TODO and tag deletion removes associations.

## Endpoints
- `POST /tags/`, `GET /tags/`, `PATCH /tags/{tag_id}`, `DELETE /tags/{tag_id}`.
- `PUT /todos/{todo_id}/tags/{tag_id}` assigns idempotently.
- `DELETE /todos/{todo_id}/tags/{tag_id}` removes an assignment idempotently.
- `GET /todos/?tag=work&tag=urgent` returns TODOs matching all supplied tags.
- TODO responses include their tags; tag responses include `todo_count`.

## Out of scope
Tag colors, global/shared tags, bulk operations, and tag search suggestions.

## Definition of done
- Routes use the existing JWT auth and enforce user ownership.
- Validation, duplicate handling, filtering, deletion, and cross-user access are tested.
- Existing TODO and auth behavior continues to pass the project test suite.
