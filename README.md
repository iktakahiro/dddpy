# Python DDD & Onion-Architecture Example and Techniques

[![A workflow to run test](https://github.com/iktakahiro/dddpy/actions/workflows/test.yaml/badge.svg)](https://github.com/iktakahiro/dddpy/actions/workflows/test.yaml)
[![Ask DeepWiki](https://deepwiki.com/badge.svg)](https://deepwiki.com/iktakahiro/dddpy)

English | [日本語](README.ja_JP.md)

* Go implementation: [oniongo](https://github.com/iktakahiro/oniongo)
* Rust implementation: [dddrs](https://github.com/iktakahiro/dddrs)

**NOTE**: This repository is an example to demonstrate "how to implement DDD architecture in a Python web application." If you use this as a reference, ensure to implement authentication and security before deploying it to a real-world environment!

* DeepWiki powered by Devin: <https://deepwiki.com/iktakahiro/dddpy>
* My blog post: <https://iktakahiro.dev/python-ddd-onion-architecture>

## Tech Stack

* [FastAPI](https://fastapi.tiangolo.com/)
* [SQLAlchemy](https://www.sqlalchemy.org/)
  * [SQLite](https://www.sqlite.org/index.html)
* [uv](https://github.com/astral-sh/uv)
* [Docker](https://www.docker.com/)

## Prerequisites

* Python 3.13 or higher
* [uv](https://github.com/astral-sh/uv) - Python package installer and resolver

## Project Setup

1. Install dependencies using uv:

```bash
make install
```

2. Run the web app

```bash
make dev
```

## Code Architecture

The directory structure is based on [Onion Architecture](https://jeffreypalermo.com/2008/07/the-onion-architecture-part-1/):

```tree
├── main.py
├── dddpy
│   ├── domain
│   │   └── todo
│   │       ├── entities
│   │       │   └── todo.py
│   │       ├── value_objects
│   │       │   ├── todo_title.py
│   │       │   ├── todo_description.py
│   │       │   ├── todo_id.py
│   │       │   └── todo_status.py
│   │       ├── repositories
│   │       │   └── todo_repository.py
│   │       └── exceptions
│   ├── infrastructure
│   │   ├── di
│   │   │   └── injection.py
│   │   └── sqlite
│   │       ├── database.py
│   │       └── todo
│   │           ├── todo_repository.py
│   │           └── todo_dto.py
│   ├── presentation
│   │   └── api
│   │       └── todo
│   │           ├── handlers
│   │           │   └── todo_api_route_handler.py
│   │           ├── schemas
│   │           │   └── todo_schema.py
│   │           └── error_messages
│   │               └── todo_error_message.py
│   └── usecase
│       └── todo
│           ├── create_todo_usecase.py
│           ├── update_todo_usecase.py
│           ├── start_todo_usecase.py
│           ├── find_todos_usecase.py
│           ├── find_todo_by_id_usecase.py
│           ├── complete_todo_usecase.py
│           └── delete_todo_usecase.py
└── tests
```

### Domain Layer

The domain layer contains the core business logic and rules. It includes:

1. Entities
2. Value Objects
3. Repository Interfaces

Here's how each component is implemented in this project:

#### 1. Entities

Entities are domain models with unique identifiers. In this project, the `Todo` class is implemented as an entity:

```python
from dataclasses import dataclass, field
from datetime import UTC, datetime


def _now() -> datetime:
    return datetime.now(UTC)


@dataclass(eq=False)
class Todo:
    id: TodoId
    title: TodoTitle
    description: TodoDescription | None = None
    status: TodoStatus = TodoStatus.NOT_STARTED
    created_at: datetime = field(default_factory=_now)
    updated_at: datetime = field(default_factory=_now)
    completed_at: datetime | None = None

    def __post_init__(self) -> None:
        # Naive datetimes are read as local time and normalized to aware UTC.
        ...

    def __eq__(self, obj: object) -> bool:
        if isinstance(obj, Todo):
            return self.id == obj.id
        return False
```

Key characteristics of entities:

* Have a unique identifier (`id`)
* Can change state (e.g., `update_title`, `update_description`, `start`, `complete` methods)
* Enforce their own lifecycle rules (e.g., `start` and `complete` raise domain errors on invalid state transitions)
* Identity is determined by the identifier (`__eq__` method implementation)
* May be created through factory methods (e.g., `create`)

In this project, the `__eq__` method is implemented to determine instance identity solely based on the `id`:

```python
def __eq__(self, obj: object) -> bool:
    if isinstance(obj, Todo):
        return self.id == obj.id  # Note: Accessing via property
    return False
```

Key points of this implementation:

* Identity is determined solely by the identifier (`id`)
* Type safety is ensured with `isinstance` check

#### 2. Value Objects

Value objects are immutable domain models without identifiers. This project implements several value objects:

```python
@dataclass(frozen=True)
class TodoTitle:
    value: str

    def __post_init__(self):
        if not self.value:
            raise ValueError('Title is required')
        if len(self.value) > 100:
            raise ValueError('Title must be 100 characters or less')
```

Key characteristics of value objects:

* Immutability guaranteed by `@dataclass(frozen=True)`
* Include value validation logic (`__post_init__`)
* No identifier
* Identity is determined by value content

#### 3. Repository Interfaces

Repositories are abstraction layers responsible for entity persistence. This project defines the `TodoRepository` interface (port) as a `typing.Protocol` ([PEP 544](https://peps.python.org/pep-0544/)):

```python
from typing import Protocol


class TodoRepository(Protocol):
    def save(self, todo: Todo) -> None:
        """Save a Todo"""

    def find_by_id(self, todo_id: TodoId) -> Todo | None:
        """Find a Todo by ID"""

    def find_all(self) -> list[Todo]:
        """Get all Todos"""

    def delete(self, todo_id: TodoId) -> None:
        """Delete a Todo by ID"""
```

Key characteristics of repositories:

* Abstract entity persistence
* Define boundaries between domain and infrastructure layers
* Concrete implementations provided in the infrastructure layer

##### Why `Protocol` instead of `ABC`?

All interfaces (ports) in this project, both repositories and use cases, are defined with `typing.Protocol` rather than `abc.ABC` + `@abstractmethod`.

| Aspect | `ABC` + `@abstractmethod` | `typing.Protocol` |
| --- | --- | --- |
| Typing model | Nominal (inheritance required) | Structural (matching shape is enough) |
| When violations are detected | At runtime (`TypeError` on instantiation) | Statically (type checker, e.g. Pyrefly) |
| Adapter dependency | Must import and inherit the ABC | Optional (can inherit explicitly) |
| Test fakes | Must inherit | Any object with the right shape works |
| Shared implementation | Possible (e.g. template method) | Not a good fit |

Since Pyrefly runs in CI, a `Protocol` enforces the contract at least as strictly as an `ABC`. Reach for `ABC` only when you need runtime enforcement or shared implementation.

The one weakness of a purely structural `Protocol` is that a drifting adapter is only reported where it is used as the port type (e.g. in the DI wiring). To keep the relationship explicit, implementations in this project **import the protocol and inherit it explicitly**, and mark implemented methods with `typing.override` ([PEP 698](https://peps.python.org/pep-0698/)):

```python
from typing import override

from dddpy.domain.todo.repositories import TodoRepository


class TodoRepositoryImpl(TodoRepository):
    @override
    def save(self, todo: Todo) -> None: ...
```

With this style, the type checker reports a signature mismatch at the implementation itself, reports a method marked `@override` that does not exist in the protocol, and refuses instantiation of a class that leaves a protocol member unimplemented.

### Infrastructure Layer

The infrastructure layer implements the interfaces defined in the domain layer. It includes:

1. Database configurations
2. Repository implementations
3. External service integrations
4. Dependency Injection (DI) setup

This layer provides concrete implementations of the abstractions defined in the domain layer, enabling the application to interact with external resources while maintaining clean separation of concerns.

#### 1. Repository Implementations

The repository implementation is done as follows:

```python
from sqlalchemy import select


class TodoRepositoryImpl(TodoRepository):
    """SQLite implementation of Todo repository interface."""

    def __init__(self, session: Session):
        """Initialize repository with SQLAlchemy session."""
        self.session = session

    @override
    def find_by_id(self, todo_id: TodoId) -> Todo | None:
        """Find a Todo by its ID."""
        row = self._find_row(todo_id)
        return row.to_entity() if row is not None else None

    @override
    def save(self, todo: Todo) -> None:
        """Insert or update a Todo item."""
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

    def _find_row(self, todo_id: TodoId) -> TodoDTO | None:
        statement = select(TodoDTO).where(TodoDTO.id == todo_id.value)
        return self.session.scalars(statement).one_or_none()
```

Unlike the repository interface, the implementation code in the infrastructure layer can contain details specific to a particular technology (SQLite in this example). It's often beneficial to clearly indicate the underlying technology in directory names (e.g., `sqlite`) or class names, rather than strictly adhering to abstract interface definitions.

#### 2. Data Transfer Object

In Onion Architecture, inner layers (like the domain layer) do not depend on outer layers (infrastructure, presentation). Therefore, when exchanging data between layers, object conversion might be necessary to prevent details of one layer (e.g., infrastructure's database model) from leaking into others. Data Transfer Objects (DTOs) fulfill this conversion role. DTOs are simple objects used to transfer data across layers.

The `TodoDTO` class example below is an SQLAlchemy model (inheriting from `Base`) and includes methods (`to_entity`, `from_entity`) for converting between itself and the domain entity (`Todo`):

```python
class TodoDTO(Base):
    """Data Transfer Object for Todo entity in SQLite database."""

    __tablename__ = 'todo'
    id: Mapped[UUID] = mapped_column(primary_key=True, autoincrement=False)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(String(1000), nullable=True)
    status: Mapped[str] = mapped_column(index=True, nullable=False)
    created_at: Mapped[int] = mapped_column(index=True, nullable=False)
    updated_at: Mapped[int] = mapped_column(index=True, nullable=False)
    completed_at: Mapped[int] = mapped_column(index=True, nullable=True)

    def to_entity(self) -> Todo:
        """Convert DTO to domain entity."""
        return Todo(
            TodoId(self.id),
            TodoTitle(self.title),
            TodoDescription(self.description) if self.description is not None else None,
            TodoStatus(self.status),
            datetime.fromtimestamp(self.created_at / 1000, tz=timezone.utc),
            datetime.fromtimestamp(self.updated_at / 1000, tz=timezone.utc),
            datetime.fromtimestamp(self.completed_at / 1000, tz=timezone.utc)
            if self.completed_at is not None
            else None,
        )

    @staticmethod
    def from_entity(todo: Todo) -> 'TodoDTO':
        """Convert domain entity to DTO."""
        return TodoDTO(
            id=todo.id.value,
            title=todo.title.value,
            description=todo.description.value if todo.description else None,
            status=todo.status.value,
            created_at=int(todo.created_at.timestamp() * 1000),
            updated_at=int(todo.updated_at.timestamp() * 1000),
            completed_at=int(todo.completed_at.timestamp() * 1000)
            if todo.completed_at is not None
            else None,
        )
```

By converting `TodoDTO` objects (dependent on SQLAlchemy) retrieved from the database into the domain layer's `Todo` entity before returning them to the use case layer, we prevent the use case layer from depending on infrastructure layer details. This also maintains consistency with the return type (`Todo` entity) defined in the repository interface.

#### 3. Dependency Injection

This project uses FastAPI's dependency injection system to manage dependencies across layers. The DI configuration is centralized in the `infrastructure/di/injection.py` module:

```python
def get_session() -> Iterator[Session]:
    """Yield a managed SQLAlchemy session for request handling."""
    session: Session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def get_todo_repository(
    session: Session = Depends(get_session, scope='function'),
) -> TodoRepository:
    """Provide a repository instance bound to the current session."""
    return new_todo_repository(session)


def get_create_todo_usecase(
    todo_repository: TodoRepository = Depends(get_todo_repository),
) -> CreateTodoUseCase:
    """Provide the create-todo use case with injected repository."""
    return new_create_todo_usecase(todo_repository)
```

Key benefits of this approach:

* **Lifecycle Management**: Function scope commits or rolls back the transaction before FastAPI sends the response, so a failed commit cannot be reported as a successful write.
* **Testability**: Dependencies can be easily mocked or replaced in tests
* **Loose Coupling**: Presentation layer depends only on use case interfaces, not implementations
* **Single Responsibility**: Each dependency provider has one clear purpose

### Usecase Layer

The usecase layer contains the application-specific business rules. It includes:

1. Usecase implementations
2. Error handling related to use cases

In this project, each use case is implemented as a separate class with a single public `execute` method, following the rule of "one public method per use case". This design ensures clear separation of concerns and makes the code more maintainable. Here's how it's implemented:

#### 1. Use Case Interface and Implementation

Each use case follows this structure:

```python
class CreateTodoUseCase(Protocol):
    """CreateTodoUseCase defines a use case interface for creating a new Todo."""

    def execute(
        self, title: TodoTitle, description: TodoDescription | None = None
    ) -> Todo:
        """execute creates a new Todo."""


class CreateTodoUseCaseImpl(CreateTodoUseCase):
    """CreateTodoUseCaseImpl implements the use case for creating a new Todo."""

    def __init__(self, todo_repository: TodoRepository):
        self.todo_repository = todo_repository

    @override
    def execute(
        self, title: TodoTitle, description: TodoDescription | None = None
    ) -> Todo:
        """execute creates a new Todo."""
        todo = Todo.create(title=title, description=description)
        self.todo_repository.save(todo)
        return todo
```

Key characteristics of use cases:

* One class per use case
* Single responsibility principle
* Clear interface definition (`typing.Protocol`, explicitly inherited by the implementation)
* Dependency injection through constructor
* Factory function for instantiation

#### 2. Error Handling

Lifecycle rules (e.g., a completed Todo cannot be started) live in the `Todo` entity, which raises domain errors when a transition is invalid. The use case checks that the entity exists (raising `TodoNotFoundError` if not), delegates the state change to the entity, saves it, and lets domain errors propagate to the presentation layer:

```python
class StartTodoUseCaseImpl(StartTodoUseCase):
    # ... __init__ ...

    @override
    def execute(self, todo_id: TodoId) -> Todo:
        todo = self.todo_repository.find_by_id(todo_id)

        if todo is None:
            raise TodoNotFoundError

        # Raises TodoAlreadyCompletedError or TodoAlreadyStartedError
        # if the state transition is invalid.
        todo.start()
        self.todo_repository.save(todo)
        return todo
```

### Presentation Layer

The presentation layer handles HTTP requests and responses. It includes:

1. FastAPI route handlers
2. Request/Response models
3. Input validation

The handlers are organized under the `presentation/api` directory, which represents the API layer of the application. Each domain (like `todo`) has its own controller, schema, and error message definitions.

## How to Use

### Option 1: Local Development

1. Ensure Python 3.13+ and uv are installed
2. Clone this repository
3. Run `make install` to install dependencies
4. Run `make dev` to start the development server
5. Access the API documentation at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### Option 2: Dev Container (VSCode)

1. Clone and open this repository using VSCode
2. Install the [Dev Containers extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)
3. Open the command palette (Cmd/Ctrl+Shift+P) and select "Dev Containers: Reopen in Container"
4. Once the container is built, run `make dev` in the terminal
5. Access the API documentation at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

![OpenAPI Doc](./screenshots/openapi_doc.png)

### Sample Requests for the RESTful API

* Create a new todo:

```bash
curl --location --request POST 'localhost:8000/todos' \
--header 'Content-Type: application/json' \
--data-raw '{
    "title": "Implement DDD architecture",
    "description": "Create a sample application using DDD principles"
}'
```

* Response of the POST request:

```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Implement DDD architecture",
    "description": "Create a sample application using DDD principles",
    "status": "not_started", # Corrected status
    "created_at": 1614007224642,
    "updated_at": 1614007224642
}
```

* Get todos:

```bash
curl --location --request GET 'localhost:8000/todos'
```

* Response of the GET request:

```json
[
    {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "title": "Implement DDD architecture",
        "description": "Create a sample application using DDD principles",
        "status": "not_started",
        "created_at": 1614007224642,
        "updated_at": 1614007224642
    }
]
```

* Start a todo:

```bash
curl --location --request PATCH 'localhost:8000/todos/550e8400-e29b-41d4-a716-446655440000/start'
```

* Complete a todo:

```bash
curl --location --request PATCH 'localhost:8000/todos/550e8400-e29b-41d4-a716-446655440000/complete'
```

* Update a todo:

```bash
curl --location --request PUT 'localhost:8000/todos/550e8400-e29b-41d4-a716-446655440000' \
--header 'Content-Type: application/json' \
--data-raw '{
    "title": "Updated title",
    "description": "Updated description"
}'
```

* Delete a todo:

```bash
curl --location --request DELETE 'localhost:8000/todos/550e8400-e29b-41d4-a716-446655440000'
```

## Development

### Running Tests

```bash
make test
```

This command runs both type checking with Pyrefly and unit tests with pytest.

### Code Quality

This project uses several tools to maintain code quality:

* [Pyrefly](https://pyrefly.org/) for static type checking
* [ruff](https://github.com/astral-sh/ruff) for linting & formatting
* [pytest](https://docs.pytest.org/) for testing

### Code Formatting

Format your code using ruff:

```bash
make format
```

### Docker Development

The project includes a `.devcontainer` configuration for Docker-based development. This ensures a consistent development environment across different machines. See [How to Use](#how-to-use) for setup instructions.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
