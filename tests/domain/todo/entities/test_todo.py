"""Test cases for the Todo entity."""

from datetime import UTC, datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import pytest

from dddpy.domain.todo.entities.todo import Todo
from dddpy.domain.todo.exceptions import (
    TodoAlreadyCompletedError,
    TodoAlreadyStartedError,
    TodoNotStartedError,
)
from dddpy.domain.todo.value_objects import (
    TodoDescription,
    TodoId,
    TodoStatus,
    TodoTitle,
)


def test_create_todo():
    """Test creating a new Todo."""
    title = TodoTitle('Test Todo')
    description = TodoDescription('Test Description')
    todo = Todo.create(title, description)

    assert isinstance(todo.id, TodoId)
    assert todo.title == title
    assert todo.description == description
    assert todo.status == TodoStatus.NOT_STARTED
    assert isinstance(todo.created_at, datetime)
    assert isinstance(todo.updated_at, datetime)
    assert todo.completed_at is None


def test_todo_properties():
    """Test Todo properties."""
    todo_id = TodoId.generate()
    title = TodoTitle('Test Todo')
    description = TodoDescription('Test Description')
    created_at = datetime.now()
    updated_at = datetime.now()

    todo = Todo(
        id=todo_id,
        title=title,
        description=description,
        status=TodoStatus.NOT_STARTED,
        created_at=created_at,
        updated_at=updated_at,
    )

    assert todo.id == todo_id
    assert todo.title == title
    assert todo.description == description
    assert todo.status == TodoStatus.NOT_STARTED
    assert todo.created_at == created_at.astimezone(UTC)
    assert todo.updated_at == updated_at.astimezone(UTC)
    assert todo.completed_at is None


def test_update_title():
    """Test updating Todo title."""
    todo = Todo.create(TodoTitle('Original Title'))
    new_title = TodoTitle('Updated Title')

    todo.update_title(new_title)

    assert todo.title == new_title
    assert todo.updated_at > todo.created_at


def test_update_description():
    """Test updating Todo description."""
    todo = Todo.create(TodoTitle('Test Todo'))
    new_description = TodoDescription('Updated Description')

    todo.update_description(new_description)

    assert todo.description == new_description
    assert todo.updated_at > todo.created_at


def test_clear_description():
    """Test clearing Todo description."""
    todo = Todo.create(TodoTitle('Test Todo'), TodoDescription('Original Description'))

    todo.update_description(None)

    assert todo.description is None
    assert todo.updated_at > todo.created_at


def _todo_with_status(status: TodoStatus) -> Todo:
    """Build a todo that is in the given lifecycle status."""
    todo = Todo.create(TodoTitle('Test Todo'))
    if status in (TodoStatus.IN_PROGRESS, TodoStatus.COMPLETED):
        todo.start()
    if status == TodoStatus.COMPLETED:
        todo.complete()
    return todo


def test_start_todo():
    """Test starting a not started Todo."""
    todo = Todo.create(TodoTitle('Test Todo'))

    todo.start()

    assert todo.status == TodoStatus.IN_PROGRESS
    assert todo.updated_at > todo.created_at
    assert todo.completed_at is None


def test_start_in_progress_todo():
    """Test that starting an in-progress Todo is rejected and changes nothing."""
    todo = _todo_with_status(TodoStatus.IN_PROGRESS)
    updated_at = todo.updated_at

    with pytest.raises(TodoAlreadyStartedError):
        todo.start()

    assert todo.status == TodoStatus.IN_PROGRESS
    assert todo.updated_at == updated_at
    assert todo.completed_at is None


def test_start_completed_todo():
    """Test that starting a completed Todo is rejected and changes nothing."""
    todo = _todo_with_status(TodoStatus.COMPLETED)
    updated_at = todo.updated_at
    completed_at = todo.completed_at

    with pytest.raises(TodoAlreadyCompletedError):
        todo.start()

    assert todo.status == TodoStatus.COMPLETED
    assert todo.updated_at == updated_at
    assert todo.completed_at == completed_at


def test_complete_todo():
    """Test completing an in-progress Todo."""
    todo = _todo_with_status(TodoStatus.IN_PROGRESS)

    todo.complete()

    assert todo.status == TodoStatus.COMPLETED
    assert todo.is_completed
    assert todo.completed_at is not None
    assert todo.updated_at == todo.completed_at


def test_complete_not_started_todo():
    """Test that completing a not started Todo is rejected and changes nothing."""
    todo = Todo.create(TodoTitle('Test Todo'))
    updated_at = todo.updated_at

    with pytest.raises(TodoNotStartedError):
        todo.complete()

    assert todo.status == TodoStatus.NOT_STARTED
    assert todo.updated_at == updated_at
    assert todo.completed_at is None


def test_complete_already_completed_todo():
    """Test that completing a completed Todo is rejected and changes nothing."""
    todo = _todo_with_status(TodoStatus.COMPLETED)
    updated_at = todo.updated_at
    completed_at = todo.completed_at

    with pytest.raises(TodoAlreadyCompletedError):
        todo.complete()

    assert todo.status == TodoStatus.COMPLETED
    assert todo.updated_at == updated_at
    assert todo.completed_at == completed_at


def test_complete_already_completed_todo_is_value_error():
    """Test that callers catching ValueError from complete() keep working."""
    todo = _todo_with_status(TodoStatus.COMPLETED)

    with pytest.raises(ValueError, match='already completed'):
        todo.complete()


@pytest.mark.parametrize(
    ('error', 'expected'),
    [
        (TodoAlreadyCompletedError, 'The Todo is already completed.'),
        (TodoAlreadyStartedError, 'The Todo is already started.'),
        (TodoNotStartedError, 'The Todo is not started.'),
    ],
)
def test_exception_messages_are_unchanged(error, expected: str):
    """Test that lifecycle exceptions keep their message and string form."""
    assert error.message == expected
    assert str(error()) == expected


def test_is_overdue():
    """Test checking if a Todo is overdue."""
    # Create a todo with specific timestamps
    created_at = datetime(2025, 3, 22)  # 2 days before deadline
    deadline = datetime(2025, 3, 24)  # deadline
    current_time = datetime(2025, 3, 23)  # 1 day before deadline

    # Test case 1: Not completed todo should not be overdue before deadline
    todo = Todo(
        id=TodoId.generate(),
        title=TodoTitle('Test Todo'),
        created_at=created_at,
        updated_at=created_at,
    )
    assert not todo.is_overdue(deadline, current_time)

    # Test case 2: Not completed todo should be overdue after deadline
    current_time = datetime(2025, 3, 25)  # 1 day after deadline
    assert todo.is_overdue(deadline, current_time)

    # Test case 3: Completed todo should never be overdue, even if completed after deadline
    todo.start()
    todo.complete()
    assert not todo.is_overdue(deadline, current_time)

    # Test case 4: Completed todo should never be overdue when completed before deadline
    todo = Todo(
        id=TodoId.generate(),
        title=TodoTitle('Test Todo'),
        created_at=created_at,
        updated_at=created_at,
    )
    todo.start()
    todo.complete()
    assert not todo.is_overdue(deadline, current_time)


def test_todo_equality():
    """Test Todo equality comparison."""
    todo_id = TodoId.generate()
    todo1 = Todo.create(TodoTitle('Test Todo'))
    todo2 = Todo.create(TodoTitle('Test Todo'))
    todo3 = Todo(
        id=todo_id,
        title=TodoTitle('Test Todo'),
        status=TodoStatus.NOT_STARTED,
    )
    todo4 = Todo(
        id=todo_id,
        title=TodoTitle('Different Title'),
        status=TodoStatus.NOT_STARTED,
    )

    assert todo1 != todo2  # Different IDs
    assert todo3 == todo4  # Same ID, different titles
    assert todo1 != 'not a todo'  # Different type


def test_generated_timestamps_are_utc():
    """Test timestamps generated during the todo lifecycle use UTC."""
    todo = Todo.create(TodoTitle('Test Todo'))
    assert todo.created_at.tzinfo is UTC
    assert todo.updated_at.tzinfo is UTC
    todo.update_title(TodoTitle('New title'))
    assert todo.updated_at.tzinfo is UTC
    todo.update_description(TodoDescription('Description'))
    assert todo.updated_at.tzinfo is UTC
    todo.start()
    assert todo.updated_at.tzinfo is UTC
    todo.complete()
    assert todo.completed_at is not None
    assert todo.completed_at.tzinfo is UTC


def _naive_local(value: datetime) -> datetime:
    """Return the naive local wall-clock representation of an aware datetime."""
    return value.astimezone().replace(tzinfo=None)


def test_is_overdue_interprets_naive_inputs_as_local_time():
    """Test naive deadlines are read as server local time."""
    todo = Todo.create(TodoTitle('Test Todo'))
    now = datetime.now(UTC)
    past = _naive_local(now - timedelta(hours=1))
    future = _naive_local(now + timedelta(hours=1))
    assert todo.is_overdue(past)
    assert not todo.is_overdue(future)
    assert todo.is_overdue(past, _naive_local(now))
    assert not todo.is_overdue(future, _naive_local(now))


def test_is_overdue_keeps_instant_of_aware_inputs():
    """Test aware inputs are compared by instant regardless of their offset."""
    todo = Todo.create(TodoTitle('Test Todo'))
    jst = timezone(timedelta(hours=9))
    deadline = datetime(2025, 1, 1, 9, tzinfo=jst)  # 2025-01-01 00:00 UTC
    assert todo.is_overdue(deadline, datetime(2025, 1, 1, 0, 0, 1, tzinfo=UTC))
    assert not todo.is_overdue(deadline, datetime(2024, 12, 31, 23, 59, tzinfo=UTC))
    assert todo.is_overdue(datetime.now(UTC) - timedelta(days=1))


def test_is_overdue_compares_instants_across_the_repeated_hour():
    """Compare instants even when the clock turns back in the same zone."""
    try:
        zone = ZoneInfo('America/New_York')
    except ZoneInfoNotFoundError:
        pytest.skip('America/New_York timezone data is unavailable')
    first = datetime(2025, 11, 2, 1, 45, tzinfo=zone, fold=0)
    second = datetime(2025, 11, 2, 1, 15, tzinfo=zone, fold=1)
    todo = Todo.create(TodoTitle('Test Todo'))

    assert todo.is_overdue(first, second)
    assert not todo.is_overdue(second, first)


def test_naive_timestamps_are_normalized_to_aware_utc():
    """Test naive constructor timestamps become aware UTC with the same instant."""
    created_at = datetime(2025, 3, 22, 10, 0, 0)
    updated_at = datetime(2025, 3, 22, 11, 0, 0)
    completed_at = datetime(2025, 3, 22, 12, 0, 0)
    todo = Todo(
        TodoId.generate(),
        TodoTitle('Test Todo'),
        created_at=created_at,
        updated_at=updated_at,
        completed_at=completed_at,
    )
    assert todo.created_at.tzinfo is UTC
    assert todo.created_at == created_at.astimezone(UTC)
    assert todo.updated_at == updated_at.astimezone(UTC)
    assert todo.completed_at is not None
    assert todo.completed_at.tzinfo is UTC
    assert todo.completed_at == completed_at.astimezone(UTC)


def test_naive_timestamps_survive_start_and_complete():
    """Test lifecycle transitions work on a todo built from naive timestamps."""
    naive = datetime(2025, 3, 22, 10, 0, 0)
    todo = Todo(
        TodoId.generate(), TodoTitle('Test Todo'), created_at=naive, updated_at=naive
    )
    todo.start()
    todo.complete()
    assert todo.created_at == naive.astimezone(UTC)
    assert todo.created_at.tzinfo is UTC
    assert todo.created_at < todo.updated_at
    assert todo.completed_at is not None
    assert todo.completed_at.tzinfo is UTC


def test_aware_timestamps_keep_their_instant():
    """Test aware constructor timestamps are not altered."""
    jst = timezone(timedelta(hours=9))
    created_at = datetime(2025, 3, 22, 10, 0, 0, tzinfo=jst)
    todo = Todo(TodoId.generate(), TodoTitle('Test Todo'), created_at=created_at)
    assert todo.created_at == created_at
    assert todo.created_at.utcoffset() == timedelta(hours=9)
