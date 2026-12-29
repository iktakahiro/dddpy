# Python DDD & Onion-Architecture Example and Techniques

[![A workflow to run test](https://github.com/iktakahiro/dddpy/actions/workflows/test.yaml/badge.svg)](https://github.com/iktakahiro/dddpy/actions/workflows/test.yaml)
[![Ask DeepWiki](https://deepwiki.com/badge.svg)](https://deepwiki.com/iktakahiro/dddpy)

English | [日本語](README.ja_JP.md)

This repository is a sample Todo REST API built with Python, FastAPI, and SQLAlchemy (SQLite) that demonstrates how to structure a web application using Domain-Driven Design (DDD) and Onion Architecture. It is intended for Python developers looking for a concrete, working reference on separating domain models, application use cases, infrastructure adapters, and HTTP endpoints.

> **Note:** This repository is a sample project focused on demonstrating DDD and Onion Architecture in Python. If you use it as a reference for a real-world service, be sure to add authentication, authorization, and other security measures before deploying to production.

Related implementations and resources:

* Go implementation: [oniongo](https://github.com/iktakahiro/oniongo)
* Rust implementation: [dddrs](https://github.com/iktakahiro/dddrs)
* DeepWiki powered by Devin: <https://deepwiki.com/iktakahiro/dddpy>
* Blog post: <https://iktakahiro.dev/python-ddd-onion-architecture>

## Tech Stack

* [FastAPI](https://fastapi.tiangolo.com/)
* [SQLAlchemy](https://www.sqlalchemy.org/)
  * [SQLite](https://www.sqlite.org/index.html)
* [uv](https://github.com/astral-sh/uv)
* [Docker](https://www.docker.com/)

## How to Use

### Prerequisites

* Python 3.13 or higher
* [uv](https://github.com/astral-sh/uv) (0.13.4 or higher) — Python package installer and resolver
* `make` (used for the convenience commands below)

### Option 1: Local Development

1. Clone this repository.
2. Install dependencies with `uv`:

   ```bash
   make install
   ```

3. Start the development server:

   ```bash
   make dev
   ```

   On startup, the application automatically creates the SQLite database file (`db/sqlite.db`) and its tables.

4. Open the interactive OpenAPI documentation at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

### Option 2: Dev Container (VSCode)

1. Clone and open this repository in VSCode.
2. Install the [Dev Containers extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers).
3. Open the Command Palette (`Cmd+Shift+P` / `Ctrl+Shift+P`) and select **Dev Containers: Reopen in Container**. The checked-in `.devcontainer/devcontainer.json` places `postCreateCommand` under `customizations`, so dependencies are not installed automatically when the container is created. Run `make install` in the container terminal if you need them before starting the server; `make dev` also installs them before starting it.
4. Once the container is ready, start the development server in the terminal:

   ```bash
   make dev
   ```

5. Open the interactive OpenAPI documentation at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

![OpenAPI Doc](./screenshots/openapi_doc.png)

### Sample Requests for the RESTful API

The API exposes the following endpoints for managing Todos:

| Method | Path | Description | Success Status |
| --- | --- | --- | --- |
| `POST` | `/todos` | Create a new Todo | `201 Created` |
| `GET` | `/todos` | List the latest Todos (up to 20, newest first) | `200 OK` |
| `GET` | `/todos/{todo_id}` | Get a single Todo by ID | `200 OK` |
| `PUT` | `/todos/{todo_id}` | Update a Todo's title and description | `200 OK` |
| `PATCH` | `/todos/{todo_id}/start` | Start a Todo (`not_started` → `in_progress`) | `200 OK` |
| `PATCH` | `/todos/{todo_id}/complete` | Complete a Todo (`in_progress` → `completed`) | `200 OK` |
| `DELETE` | `/todos/{todo_id}` | Delete a Todo by ID | `204 No Content` |

* Create a new Todo:

```bash
curl --location --request POST 'localhost:8000/todos' \
--header 'Content-Type: application/json' \
--data-raw '{
    "title": "Implement DDD architecture",
    "description": "Create a sample application using DDD principles"
}'
```

* Response of the `POST` request:

```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Implement DDD architecture",
    "description": "Create a sample application using DDD principles",
    "status": "not_started",
    "created_at": 1614007224642,
    "updated_at": 1614007224642,
    "completed_at": null
}
```

* List Todos:

```bash
curl --location --request GET 'localhost:8000/todos'
```

* Response of the `GET` request:

```json
[
    {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "title": "Implement DDD architecture",
        "description": "Create a sample application using DDD principles",
        "status": "not_started",
        "created_at": 1614007224642,
        "updated_at": 1614007224642,
        "completed_at": null
    }
]
```

* Get a Todo by ID:

```bash
curl --location --request GET 'localhost:8000/todos/550e8400-e29b-41d4-a716-446655440000'
```

* Start a Todo:

```bash
curl --location --request PATCH 'localhost:8000/todos/550e8400-e29b-41d4-a716-446655440000/start'
```

* Complete a Todo:

```bash
curl --location --request PATCH 'localhost:8000/todos/550e8400-e29b-41d4-a716-446655440000/complete'
```

* Update a Todo:

```bash
curl --location --request PUT 'localhost:8000/todos/550e8400-e29b-41d4-a716-446655440000' \
--header 'Content-Type: application/json' \
--data-raw '{
    "title": "Updated title",
    "description": "Updated description"
}'
```

* Delete a Todo:

```bash
curl --location --request DELETE 'localhost:8000/todos/550e8400-e29b-41d4-a716-446655440000'
```

## Code Architecture

This repository is structured around [Onion Architecture](https://jeffreypalermo.com/2008/07/the-onion-architecture-part-1/). The application is divided into four concentric layers, with dependencies pointing inward toward the domain:

```text
Presentation (FastAPI) ──▶ Use Case ──▶ Domain
                              ▲           ▲
Infrastructure (SQLite / DI) ─┴───────────┘
```

* **Domain layer** (`dddpy/domain`) sits at the center and has no dependencies on other layers or external frameworks. It defines entities, value objects, domain exceptions, and repository interfaces (ports).
* **Use Case layer** (`dddpy/usecase`) depends only on the domain layer. It orchestrates application-specific workflows through repository interfaces.
* **Infrastructure layer** (`dddpy/infrastructure`) implements domain repository interfaces using SQLAlchemy/SQLite and wires dependencies together in `dddpy/infrastructure/di/injection.py`.
* **Presentation layer** (`dddpy/presentation`) exposes the HTTP API with FastAPI, depending on use case interfaces and domain types while receiving concrete instances through dependency injection.

### Directory Structure

While there is no single prescribed layout for Onion Architecture, this repository organizes the codebase as follows:

```tree
├── main.py
├── dddpy
│   ├── domain
│   │   └── todo
│   │       ├── entities
│   │       │   └── todo.py
│   │       ├── exceptions
│   │       │   ├── todo_already_completed_error.py
│   │       │   ├── todo_already_started_error.py
│   │       │   ├── todo_not_found_error.py
│   │       │   └── todo_not_started_error.py
│   │       ├── repositories
│   │       │   └── todo_repository.py
│   │       └── value_objects
│   │           ├── todo_description.py
│   │           ├── todo_id.py
│   │           ├── todo_status.py
│   │           └── todo_title.py
│   ├── infrastructure
│   │   ├── di
│   │   │   └── injection.py
│   │   └── sqlite
│   │       ├── database.py
│   │       └── todo
│   │           ├── todo_dto.py
│   │           └── todo_repository.py
│   ├── presentation
│   │   └── api
│   │       └── todo
│   │           ├── error_messages
│   │           │   ├── todo_already_completed_error_message.py
│   │           │   ├── todo_already_started_error_message.py
│   │           │   ├── todo_not_found_error_message.py
│   │           │   └── todo_not_started_error_message.py
│   │           ├── handlers
│   │           │   └── todo_api_route_handler.py
│   │           └── schemas
│   │               ├── todo_create_schema.py
│   │               ├── todo_schema.py
│   │               └── todo_update_schema.py
│   └── usecase
│       └── todo
│           ├── complete_todo_usecase.py
│           ├── create_todo_usecase.py
│           ├── delete_todo_usecase.py
│           ├── find_todo_by_id_usecase.py
│           ├── find_todos_usecase.py
│           ├── start_todo_usecase.py
│           └── update_todo_usecase.py
└── tests
```

### Domain Layer

The domain layer contains the core business logic and rules. It consists of:

1. Entities
2. Value Objects
3. Repository Interfaces
4. Domain Exceptions

#### 1. Entities

Entities are domain models defined by a unique identifier rather than by their attribute values. In this project, the `Todo` class is implemented as an entity:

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

* Have a unique identifier (`id`).
* Can mutate state through domain methods (e.g., `update_title`, `update_description`, `start`, and `complete`).
* Enforce their own lifecycle rules (e.g., `start` and `complete` raise domain exceptions on invalid state transitions).
* Determine identity solely by identifier: `@dataclass(eq=False)` disables field-by-field equality so `__eq__` compares only `self.id == obj.id` after checking `isinstance(obj, Todo)`, paired with `__hash__` based on `self.id`.
* Provide factory methods for creation (e.g., `Todo.create`).

#### 2. Value Objects

Value objects are immutable domain models without an identifier. This project implements `TodoId`, `TodoTitle`, `TodoDescription`, and `TodoStatus` as value objects (for example, `TodoTitle`):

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

* `TodoId`, `TodoTitle`, and `TodoDescription` are frozen dataclasses (`@dataclass(frozen=True)`), which keeps them immutable. `TodoStatus` is an `Enum` of the allowed states.
* `TodoTitle` and `TodoDescription` validate their values on construction in `__post_init__`.
* They have no identity field; equality is determined by all contained values.

#### 3. Repository Interfaces

Repositories abstract entity persistence behind interfaces owned by the domain layer. This project defines the `TodoRepository` interface (port) using `typing.Protocol` ([PEP 544](https://peps.python.org/pep-0544/)):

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

* Abstract entity persistence away from storage details.
* Define the boundary between the domain layer and the infrastructure layer.
* Are implemented concretely in the infrastructure layer.

##### Why `Protocol` instead of `ABC`?

All interfaces (ports) in this project, both repositories and use cases, are defined with `typing.Protocol` rather than `abc.ABC` + `@abstractmethod`.

| Aspect | `ABC` + `@abstractmethod` | `typing.Protocol` |
| --- | --- | --- |
| Typing model | Nominal (inheritance required) | Structural (matching shape is enough) |
| When violations are detected | At runtime (`TypeError` on instantiation) | Statically (type checker, e.g. ty) |
| Adapter dependency | Must import and inherit the ABC | Optional (can inherit explicitly) |
| Test fakes | Must inherit | Any object with the right shape works |
| Shared implementation | Possible (e.g. template method) | Not a good fit |

Since ty runs in CI, a `Protocol` enforces the contract at least as strictly as an `ABC`. Reach for `ABC` only when you need runtime enforcement or shared implementation.

One limitation of a purely structural `Protocol` is that a drifting adapter is only reported where it is passed as the port type (for example, in the DI wiring). To make the relationship explicit and catch mismatches at the definition site, implementations in this project **import the protocol and inherit it explicitly**, and mark each implemented method with `typing.override` ([PEP 698](https://peps.python.org/pep-0698/)):

```python
from typing import override

from dddpy.domain.todo.repositories import TodoRepository


class TodoRepositoryImpl(TodoRepository):
    @override
    def save(self, todo: Todo) -> None: ...
```

With this convention, the type checker reports signature mismatches directly on the implementation class, flags any `@override` method that does not exist on the protocol, and rejects instantiation when a protocol member is left unimplemented.

#### 4. Domain Exceptions

Domain-specific failure conditions are represented as explicit exception classes under `dddpy/domain/todo/exceptions/`: `TodoNotFoundError`, `TodoAlreadyStartedError`, `TodoNotStartedError`, and `TodoAlreadyCompletedError`. Keeping these exceptions in the domain layer lets entities and use cases signal business-rule violations without depending on HTTP status codes or framework errors.

### Use Case Layer

The use case layer holds application-specific workflows and coordinates domain objects with repositories. It consists of:

1. Use case interfaces and implementations
2. Use case error handling

Each use case is implemented as a dedicated class with a single public `execute` method ("one public method per use case"), keeping responsibilities focused and straightforward to test.

#### 1. Use Case Interface and Implementation

Each use case follows this pattern:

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

* One class per use case, adhering to the single-responsibility principle.
* Clear interface definition using `typing.Protocol`, explicitly inherited by the implementation class.
* Dependencies (such as `TodoRepository`) injected through the constructor.
* Instantiated via a factory function (e.g., `new_create_todo_usecase`) that returns the interface type.

#### 2. Error Handling

Lifecycle rules (such as preventing a completed Todo from being started again) live in the `Todo` entity, which raises domain exceptions when a transition is invalid. The use case checks that the target entity exists (raising `TodoNotFoundError` if not), delegates the state change to the entity, persists the result, and lets domain exceptions propagate to the presentation layer:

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

### Infrastructure Layer

The infrastructure layer provides concrete implementations for the abstractions defined in the domain layer and wires application components together. In this repository, it includes:

1. Database configuration (`dddpy/infrastructure/sqlite/database.py`)
2. Repository implementation (`dddpy/infrastructure/sqlite/todo/todo_repository.py`)
3. Data Transfer Object (`dddpy/infrastructure/sqlite/todo/todo_dto.py`)
4. Dependency Injection (DI) setup (`dddpy/infrastructure/di/injection.py`)

In larger applications, integrations with external services would also live in this layer.

#### 1. Repository Implementations

The SQLite repository is implemented as follows:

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

Unlike the repository interface in the domain layer, the infrastructure implementation is free to rely on technology-specific details (SQLite and SQLAlchemy here). Naming directories (such as `sqlite`) or classes after the underlying technology helps make those concrete dependencies clear.

#### 2. Data Transfer Object (DTO)

In Onion Architecture, inner layers (such as the domain and use case layers) do not depend on outer layers (infrastructure and presentation). To keep database-specific models from leaking inward across layer boundaries, this project uses a Data Transfer Object (DTO) to translate between the persistence model and the domain entity.

`TodoDTO` is a SQLAlchemy declarative model (inheriting from `Base`) with `to_entity` and `from_entity` methods for converting between database rows and `Todo` entities:

```python
class TodoDTO(Base):
    """Data Transfer Object for Todo entity in SQLite database."""

    __tablename__ = 'todo'
    id: Mapped[UUID] = mapped_column(primary_key=True, autoincrement=False)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    status: Mapped[str] = mapped_column(index=True, nullable=False)
    created_at: Mapped[int] = mapped_column(index=True, nullable=False)
    updated_at: Mapped[int] = mapped_column(index=True, nullable=False)
    completed_at: Mapped[int | None] = mapped_column(index=True, nullable=True)

    def to_entity(self) -> Todo:
        """Convert DTO to domain entity."""
        return Todo(
            TodoId(self.id),
            TodoTitle(self.title),
            TodoDescription(self.description) if self.description is not None else None,
            TodoStatus(self.status),
            datetime.fromtimestamp(self.created_at / 1000, tz=UTC),
            datetime.fromtimestamp(self.updated_at / 1000, tz=UTC),
            datetime.fromtimestamp(self.completed_at / 1000, tz=UTC)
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

Converting SQLAlchemy-backed `TodoDTO` instances into `Todo` entities before returning from the repository keeps the use case layer decoupled from SQLAlchemy and matches the `Todo` return type defined on `TodoRepository`.

#### 3. Dependency Injection

This project uses FastAPI's dependency injection system to assemble dependencies across layers. All providers are centralized in `dddpy/infrastructure/di/injection.py`:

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

* **Lifecycle management**: Using `scope='function'` commits or rolls back the SQLAlchemy transaction before FastAPI sends the response, preventing a failed commit from being reported as a successful write.
* **Testability**: Dependencies can be overridden cleanly in tests (for example, via FastAPI's `dependency_overrides`).
* **Loose coupling**: Route handlers depend on use case interfaces rather than concrete implementations.
* **Single responsibility**: Each dependency provider focuses on constructing one component.

### Presentation Layer

The presentation layer handles HTTP requests and responses. It consists of:

1. FastAPI route handlers (`dddpy/presentation/api/todo/handlers/todo_api_route_handler.py`)
2. Request and response schemas (`dddpy/presentation/api/todo/schemas/`)
3. Error response models (`dddpy/presentation/api/todo/error_messages/`)

Routes are organized by domain under `dddpy/presentation/api/` and registered on the FastAPI application in `main.py` via `TodoApiRouteHandler.register_routes(app)`. Request payloads are validated with Pydantic schemas (`TodoCreateSchema` and `TodoUpdateSchema`), domain exceptions raised by entities or use cases are translated into HTTP responses (such as `400 Bad Request` and `404 Not Found`), and domain entities are converted to `TodoSchema` for JSON serialization.

## Development

### Running Tests

```bash
make test
```

This command runs both type checking with ty and unit tests with pytest.

To check types only, run `make typecheck` or `uv run --frozen --extra dev ty check`.
ty checks `main.py` and `dddpy`, as configured in `[tool.ty.src]` in `pyproject.toml`.

### Code Quality

This project uses several tools to maintain code quality:

* [ty](https://docs.astral.sh/ty/) for static type checking
* [ruff](https://github.com/astral-sh/ruff) for linting & formatting
* [pytest](https://docs.pytest.org/) for testing

### Code Formatting

Format the code using ruff:

```bash
make format
```

To run lint checks with ruff:

```bash
make lint
```

### Docker Development

This repository includes a `.devcontainer` configuration for Docker-based development, providing a consistent environment across machines. See [How to Use](#how-to-use) for setup instructions.

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
