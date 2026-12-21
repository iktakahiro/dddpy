"""Define request schema for updating todos."""

from pydantic import BaseModel, Field

from dddpy.domain.todo.value_objects.todo_description import MAX_DESCRIPTION_LENGTH
from dddpy.domain.todo.value_objects.todo_title import MAX_TITLE_LENGTH


class TodoUpdateSchema(BaseModel):
    """Validate the payload for updating a todo."""

    title: str = Field(
        min_length=1, max_length=MAX_TITLE_LENGTH, examples=['Complete the project']
    )
    description: str | None = Field(
        default=None,
        max_length=MAX_DESCRIPTION_LENGTH,
        examples=['Finish implementing the DDD architecture'],
    )
