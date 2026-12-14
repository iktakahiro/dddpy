"""SQLite implementation of Todo repository."""

from typing import override

from sqlalchemy import delete, select
from sqlalchemy.orm.session import Session

from dddpy.domain.todo.entities import Todo
from dddpy.domain.todo.repositories import TodoRepository
from dddpy.domain.todo.value_objects import TodoId
from dddpy.infrastructure.sqlite.todo import TodoDTO


class TodoRepositoryImpl(TodoRepository):
    """Persist todos using SQLAlchemy and a SQLite backend."""

    def __init__(self, session: Session):
        """Store the SQLAlchemy session dependency.

        Args:
            session: Active SQLAlchemy session bound to the SQLite engine.
        """
        self.session = session

    @override
    def find_by_id(self, todo_id: TodoId) -> Todo | None:
        """Return a todo matching the provided identifier.

        Args:
            todo_id: Identifier of the todo to fetch.

        Returns:
            Optional[Todo]: The matching todo when found; otherwise None.
        """
        row = self._find_row(todo_id)
        return row.to_entity() if row is not None else None

    @override
    def find_all(self) -> list[Todo]:
        """Return todos ordered by creation date with an upper limit.

        Returns:
            List[Todo]: Up to 20 todos sorted by newest first.
        """
        statement = select(TodoDTO).order_by(TodoDTO.created_at.desc()).limit(20)
        rows = self.session.scalars(statement)
        return [todo_dto.to_entity() for todo_dto in rows]

    @override
    def save(self, todo: Todo) -> None:
        """Persist new or updated todo data.

        Args:
            todo: Todo entity to create or update.
        """
        todo_dto = TodoDTO.from_entity(todo)
        existing_todo = self._find_row(todo.id)
        if existing_todo is None:
            self.session.add(todo_dto)
        else:
            existing_todo.title = todo_dto.title
            existing_todo.description = todo_dto.description
            existing_todo.status = todo_dto.status
            existing_todo.updated_at = todo_dto.updated_at
            existing_todo.completed_at = todo_dto.completed_at

    @override
    def delete(self, todo_id: TodoId) -> None:
        """Remove a todo by its identifier.

        Args:
            todo_id: Identifier of the todo to delete.
        """
        statement = delete(TodoDTO).where(TodoDTO.id == todo_id.value)
        self.session.execute(statement)

    def _find_row(self, todo_id: TodoId) -> TodoDTO | None:
        statement = select(TodoDTO).where(TodoDTO.id == todo_id.value)
        return self.session.scalars(statement).one_or_none()


def new_todo_repository(session: Session) -> TodoRepository:
    """Instantiate a SQLite-backed todo repository.

    Args:
        session: Active SQLAlchemy session bound to the SQLite engine.

    Returns:
        TodoRepository: Configured repository implementation.
    """
    return TodoRepositoryImpl(session)
