# Python DDD & Onion-Architecture Example and Techniques

[![A workflow to run test](https://github.com/iktakahiro/dddpy/actions/workflows/test.yaml/badge.svg)](https://github.com/iktakahiro/dddpy/actions/workflows/test.yaml)
[![Ask DeepWiki](https://deepwiki.com/badge.svg)](https://deepwiki.com/iktakahiro/dddpy)

[English](README.md) | 日本語

このリポジトリは、Python・FastAPI・SQLAlchemy（SQLite）を用いて、ドメイン駆動設計（DDD）とオニオンアーキテクチャに基づく Web アプリケーションの構成方法を実践的に示した Todo REST API のサンプルです。ドメインモデル、ユースケース、インフラ実装、HTTP エンドポイントをどのように分離・設計するかの具体的なリファレンスを探している Python 開発者を対象としています。

> **注意:** このリポジトリは、Python における DDD とオニオンアーキテクチャの実装例を示すためのサンプルプロジェクトです。実際のサービス開発の参考にする場合は、本番環境へデプロイする前に認証・認可をはじめとするセキュリティ対策を必ず実装してください。

関連実装や参考資料は以下をご覧ください。

* Go 実装版: [oniongo](https://github.com/iktakahiro/oniongo)
* Rust 実装版: [dddrs](https://github.com/iktakahiro/dddrs)
* DeepWiki powered by Devin: <https://deepwiki.com/iktakahiro/dddpy>
* ブログ記事: [Python DDD オニオンアーキテクチャ](https://iktakahiro.dev/python-ddd-onion-architecture)

## 技術スタック

* [FastAPI](https://fastapi.tiangolo.com/)
* [SQLAlchemy](https://www.sqlalchemy.org/)
  * [SQLite](https://www.sqlite.org/index.html)
* [uv](https://github.com/astral-sh/uv)
* [Docker](https://www.docker.com/)

## 起動方法

### 前提条件

* Python 3.13 以上
* [uv](https://github.com/astral-sh/uv)（0.13.4 以上）— Python パッケージインストーラー＆リゾルバー
* `make`（以下のコマンド実行に使用します）

### オプション 1: ローカル開発

1. このリポジトリをクローンします。
2. `uv` を使用して依存関係をインストールします。

   ```bash
   make install
   ```

3. 開発サーバーを起動します。

   ```bash
   make dev
   ```

   起動時に SQLite のデータベースファイル（`db/sqlite.db`）とテーブルが自動的に作成されます。

4. ブラウザで [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) にアクセスし、OpenAPI ドキュメントを確認します。

### オプション 2: Dev Container（VSCode）

1. このリポジトリをクローンし、VSCode で開きます。
2. [Dev Containers 拡張機能](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)をインストールします。
3. コマンドパレット（`Cmd+Shift+P` / `Ctrl+Shift+P`）を開き、**Dev Containers: Reopen in Container** を選択します。チェックインされている `.devcontainer/devcontainer.json` では `postCreateCommand` が `customizations` の下に置かれているため、コンテナ作成時に依存関係は自動ではインストールされません。サーバー起動前に依存関係が必要な場合は、コンテナのターミナルで `make install` を実行してください。`make dev` を実行した場合も、起動前に依存関係がインストールされます。
4. コンテナの準備が完了したら、ターミナルで開発サーバーを起動します。

   ```bash
   make dev
   ```

5. ブラウザで [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) にアクセスし、OpenAPI ドキュメントを確認します。

![OpenAPI Doc](./screenshots/openapi_doc.png)

### RESTful API のサンプルリクエスト

Todo を操作するために、以下のエンドポイントを提供しています。

| メソッド | パス | 概要 | 成功ステータス |
| --- | --- | --- | --- |
| `POST` | `/todos` | 新しい Todo を作成する | `201 Created` |
| `GET` | `/todos` | 最新の Todo 一覧を取得する（作成日時の新しい順に最大 20 件） | `200 OK` |
| `GET` | `/todos/{todo_id}` | 指定した ID の Todo を 1 件取得する | `200 OK` |
| `PUT` | `/todos/{todo_id}` | 指定した ID の Todo のタイトルと説明を更新する | `200 OK` |
| `PATCH` | `/todos/{todo_id}/start` | Todo を開始する（`not_started` → `in_progress`） | `200 OK` |
| `PATCH` | `/todos/{todo_id}/complete` | Todo を完了する（`in_progress` → `completed`） | `200 OK` |
| `DELETE` | `/todos/{todo_id}` | 指定した ID の Todo を削除する | `204 No Content` |

* 新しい Todo を作成する

```bash
curl --location --request POST 'localhost:8000/todos' \
--header 'Content-Type: application/json' \
--data-raw '{
    "title": "Implement DDD architecture",
    "description": "Create a sample application using DDD principles"
}'
```

* `POST` リクエストのレスポンス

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

* Todo 一覧を取得する

```bash
curl --location --request GET 'localhost:8000/todos'
```

* `GET` リクエストのレスポンス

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

* ID を指定して Todo を取得する

```bash
curl --location --request GET 'localhost:8000/todos/550e8400-e29b-41d4-a716-446655440000'
```

* Todo を開始する

```bash
curl --location --request PATCH 'localhost:8000/todos/550e8400-e29b-41d4-a716-446655440000/start'
```

* Todo を完了する

```bash
curl --location --request PATCH 'localhost:8000/todos/550e8400-e29b-41d4-a716-446655440000/complete'
```

* Todo を更新する

```bash
curl --location --request PUT 'localhost:8000/todos/550e8400-e29b-41d4-a716-446655440000' \
--header 'Content-Type: application/json' \
--data-raw '{
    "title": "更新されたタイトル",
    "description": "更新された説明"
}'
```

* Todo を削除する

```bash
curl --location --request DELETE 'localhost:8000/todos/550e8400-e29b-41d4-a716-446655440000'
```

## ソフトウェアアーキテクチャ

このリポジトリのアーキテクチャは、[オニオンアーキテクチャ](https://jeffreypalermo.com/2008/07/the-onion-architecture-part-1/)に基づいています。アプリケーションを同心円状の 4 つの層に分割し、依存関係が常に外側から内側のドメイン層へ向かうように設計しています。

```text
プレゼンテーション層 (FastAPI) ──▶ ユースケース層 ──▶ ドメイン層
                                         ▲                ▲
インフラ層 (SQLite / DI) ────────────────┴────────────────┘
```

* **ドメイン層**（`dddpy/domain`）は中心に位置し、他の層や外部フレームワークに一切依存しません。エンティティ、値オブジェクト、ドメイン例外、リポジトリインターフェース（ポート）を定義します。
* **ユースケース層**（`dddpy/usecase`）はドメイン層のみに依存し、リポジトリインターフェースを通じてアプリケーション固有の処理フローを組み立てます。
* **インフラ層**（`dddpy/infrastructure`）は SQLAlchemy と SQLite によるリポジトリの具象実装を提供し、`dddpy/infrastructure/di/injection.py` で各コンポーネントの依存関係を組み立てます。
* **プレゼンテーション層**（`dddpy/presentation`）は FastAPI による HTTP API を提供し、ユースケースのインターフェースとドメインの型に依存しながら、具象インスタンスは依存性注入（DI）経由で受け取ります。

### ディレクトリ構成

オニオンアーキテクチャのディレクトリ構成に唯一の正解はありませんが、このリポジトリでは次の構成を採用しています。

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

### ドメイン層

ドメイン層には、コアとなるビジネスロジックとルールを配置します。主に以下の 4 つの要素で構成されています。

1. エンティティ
2. 値オブジェクト
3. リポジトリインターフェース
4. ドメイン例外

#### 1. エンティティ

エンティティは、属性の値ではなく一意の識別子によって同一性が決まるドメインモデルです。このプロジェクトでは、`Todo` クラスをエンティティとして実装しています。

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

エンティティの主な特徴は次のとおりです。

* 一意の識別子（`id`）を持ちます。
* ドメインメソッド（例: `update_title`、`update_description`、`start`、`complete`）を通じて状態を変更できます。
* 自身のライフサイクルルールを保証します（例: `start` や `complete` は不正な状態遷移に対してドメイン例外を送出します）。
* 同一性は識別子のみによって判断されます。`@dataclass(eq=False)` により全フィールド比較を無効化し、`isinstance(obj, Todo)` で型を確認したうえで `self.id == obj.id` を比較する `__eq__` と、`self.id` に基づく `__hash__` を実装しています。
* 生成用のファクトリメソッド（例: `Todo.create`）を提供します。

#### 2. 値オブジェクト

値オブジェクトは、識別子を持たない不変のドメインモデルです。このプロジェクトでは、`TodoId`、`TodoTitle`、`TodoDescription`、`TodoStatus` を値オブジェクトとして実装しています（以下は `TodoTitle` の例です）。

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

値オブジェクトの主な特徴は次のとおりです。

* `TodoId`、`TodoTitle`、`TodoDescription` は frozen dataclass（`@dataclass(frozen=True)`）として実装されており、不変性が保たれます。`TodoStatus` は、取りうる状態を表す `Enum` です。
* `TodoTitle` と `TodoDescription` は、生成時に `__post_init__` で値を検証します。
* 識別子を持たず、保持するすべての値の内容によって同一性が決まります。

#### 3. リポジトリインターフェース

リポジトリは、エンティティの永続化をドメイン層側から抽象化するためのインターフェース（ポート）です。このプロジェクトでは、`TodoRepository` を `typing.Protocol`（[PEP 544](https://peps.python.org/pep-0544/)）で定義しています。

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

リポジトリの主な特徴は次のとおりです。

* ストレージの詳細からエンティティの永続化を抽象化します。
* ドメイン層とインフラ層の境界を明確に定義します。
* 具象実装はインフラ層に配置します。

##### なぜ `ABC` ではなく `Protocol` なのか

このプロジェクトでは、リポジトリ・ユースケースを含むすべてのインターフェース（ポート）を `abc.ABC` + `@abstractmethod` ではなく `typing.Protocol` で定義しています。

| 観点 | `ABC` + `@abstractmethod` | `typing.Protocol` |
| --- | --- | --- |
| 型付けの方式 | 名前的（継承が必要） | 構造的（メソッドの形が合えば適合） |
| 違反の検出タイミング | 実行時（インスタンス生成時に `TypeError`） | 静的チェック（ty などの型チェッカー） |
| アダプタ側の依存 | 抽象クラスの import と継承が必須 | 不要（明示的に継承することもできる） |
| テスト用 fake | 継承が必要 | 形が合えばそのまま使える |
| 共通実装の提供 | できる（テンプレートメソッドなど） | 基本的に不向き |

CI で ty を回しているため、`Protocol` でも契約の強制力は `ABC` と同等以上です。`ABC` は「実行時に強制したい」「共通実装を持たせたい」ときの選択肢と位置づけています。

純粋に構造的な `Protocol` には、アダプタが契約からずれていても、ポートの型として使う箇所（DI の組み立て箇所など）でしか検出されないという弱点があります。そこでこのプロジェクトでは、実装クラスが **Protocol を明示的に import して継承** し、実装したメソッドに `typing.override`（[PEP 698](https://peps.python.org/pep-0698/)）を付ける方式に統一しています。

```python
from typing import override

from dddpy.domain.todo.repositories import TodoRepository


class TodoRepositoryImpl(TodoRepository):
    @override
    def save(self, todo: Todo) -> None: ...
```

この方式により、実装クラスの定義箇所でシグネチャの不一致が報告され、Protocol に存在しないメソッドへの `@override` も検出されるほか、未実装のメンバーが残ったクラスのインスタンス化も防げます。

#### 4. ドメイン例外

ドメイン固有の異常系は、`dddpy/domain/todo/exceptions/` に明示的な例外クラスとして定義しています（`TodoNotFoundError`、`TodoAlreadyStartedError`、`TodoNotStartedError`、`TodoAlreadyCompletedError`）。これらをドメイン層に配置することで、エンティティやユースケースが HTTP ステータスコードやフレームワークに依存せずにビジネスルール違反を表現できます。

### ユースケース層

ユースケース層には、アプリケーション固有のワークフローを配置し、ドメインオブジェクトとリポジトリを協調させます。主に以下の要素で構成されています。

1. ユースケースのインターフェースと実装
2. ユースケースにおけるエラーハンドリング

このプロジェクトでは「1 つのユースケースに 1 つのパブリックメソッド」という方針を採用し、各ユースケースを単一の `execute` メソッドを持つ独立したクラスとして実装しています。これにより責務が明確になり、保守性やテスト容易性が高まります。

#### 1. ユースケースインターフェースと実装

各ユースケースは以下の構造に従って実装しています。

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

ユースケースの主な特徴は次のとおりです。

* ユースケースごとに 1 つのクラスを用意し、単一責任の原則に従っています。
* インターフェースを `typing.Protocol` で定義し、実装クラスが明示的に継承しています。
* `TodoRepository` などの依存関係はコンストラクタ経由で注入します。
* インスタンス生成用のファクトリ関数（例: `new_create_todo_usecase`）を用意し、インターフェース型として返します。

#### 2. エラーハンドリング

ライフサイクルに関するルール（例: 完了済みの Todo は開始できない）は `Todo` エンティティが保持し、不正な状態遷移に対してドメイン例外を送出します。ユースケースは対象エンティティの存在確認（存在しない場合は `TodoNotFoundError` を送出）とエンティティへの処理委譲・永続化のみを担当し、発生したドメイン例外はそのままプレゼンテーション層へ伝播させます。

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

### インフラ層

インフラ層は、ドメイン層で定義された抽象化の具象実装と、アプリケーション全体の依存関係の組み立てを担います。このリポジトリでは、以下の要素で構成されています。

1. データベース設定（`dddpy/infrastructure/sqlite/database.py`）
2. リポジトリの実装（`dddpy/infrastructure/sqlite/todo/todo_repository.py`）
3. Data Transfer Object（`dddpy/infrastructure/sqlite/todo/todo_dto.py`）
4. 依存性注入（DI）の設定（`dddpy/infrastructure/di/injection.py`）

より大規模なアプリケーションでは、外部サービスとの連携処理もこの層に配置します。

#### 1. リポジトリの実装

SQLite を用いたリポジトリの実装は次のとおりです。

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

ドメイン層のリポジトリインターフェースとは異なり、インフラ層の実装には特定の技術（この例では SQLite や SQLAlchemy）に依存する詳細を含めることができます。具体的な技術名をディレクトリ名（例: `sqlite`）やクラス名に含めることで、依存している技術がひと目で分かるようにしています。

#### 2. Data Transfer Object (DTO)

オニオンアーキテクチャでは、内側の層（ドメイン層・ユースケース層）が外側の層（インフラ層・プレゼンテーション層）に依存しないように設計します。データベース固有のモデルが内側の層へ漏れ出すのを防ぐため、このプロジェクトでは Data Transfer Object（DTO）を用いて永続化モデルとドメインエンティティを相互変換しています。

以下の `TodoDTO` は SQLAlchemy の宣言的モデル（`Base` を継承）であり、データベースのレコードと `Todo` エンティティを相互に変換する `to_entity` および `from_entity` メソッドを備えています。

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

データベースから取得した SQLAlchemy 依存の `TodoDTO` をドメイン層の `Todo` エンティティへ変換してから返すことで、ユースケース層が SQLAlchemy に依存するのを防ぎ、`TodoRepository` で定義された戻り値の型（`Todo`）との整合性も保てます。

#### 3. 依存性注入（Dependency Injection）

このプロジェクトでは、FastAPI の依存性注入システムを使って層間の依存関係を管理しています。依存性プロバイダーはすべて `dddpy/infrastructure/di/injection.py` に集約しています。

```python
def get_session() -> Iterator[Session]:
    """リクエスト処理用の管理されたSQLAlchemyセッションを提供します。"""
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
    """現在のセッションに紐づくリポジトリインスタンスを提供します。"""
    return new_todo_repository(session)


def get_create_todo_usecase(
    todo_repository: TodoRepository = Depends(get_todo_repository),
) -> CreateTodoUseCase:
    """リポジトリが注入されたcreate-todoユースケースを提供します。"""
    return new_create_todo_usecase(todo_repository)
```

このアプローチの主な利点は次のとおりです。

* **ライフサイクル管理**: `scope='function'` を指定することで、FastAPI がレスポンスを送信する前にトランザクションをコミットまたはロールバックし、コミットに失敗した書き込みが成功として返されるのを防ぎます。
* **テスタビリティ**: テスト時に FastAPI の `dependency_overrides` などを用いて依存関係を簡単に差し替えられます。
* **疎結合**: ルートハンドラは具象実装ではなく、ユースケースのインターフェースにのみ依存します。
* **単一責任**: 各依存性プロバイダーが 1 つのコンポーネントの生成に専念できます。

### プレゼンテーション層

プレゼンテーション層は、HTTP リクエストの受付とレスポンスの返却を担当します。主に以下の要素で構成されています。

1. FastAPI ルートハンドラ（`dddpy/presentation/api/todo/handlers/todo_api_route_handler.py`）
2. リクエスト・レスポンススキーマ（`dddpy/presentation/api/todo/schemas/`）
3. エラーレスポンス定義（`dddpy/presentation/api/todo/error_messages/`）

ルートはドメイン単位で `dddpy/presentation/api/` 配下に整理されており、`main.py` から `TodoApiRouteHandler.register_routes(app)` を呼び出して FastAPI アプリケーションへ登録します。リクエストボディの検証には Pydantic スキーマ（`TodoCreateSchema`・`TodoUpdateSchema`）を用い、エンティティやユースケースから送出されたドメイン例外を適切な HTTP レスポンス（`400 Bad Request` や `404 Not Found` など）へ変換したうえで、ドメインエンティティを `TodoSchema` として JSON シリアライズして返却します。

## 開発

### テストの実行

```bash
make test
```

このコマンドは、tyによる型チェックとpytestによるユニットテストの両方を実行します。

To check types only, run `make typecheck` or `uv run --frozen --extra dev ty check`.
ty checks `main.py` and `dddpy`, as configured in `[tool.ty.src]` in `pyproject.toml`.

### コードの品質について

このプロジェクトでは、コード品質を維持するために以下のツールを使用しています：

* [ty](https://docs.astral.sh/ty/) - 静的型チェック
* [ruff](https://github.com/astral-sh/ruff) - Linter と Formatter
* [pytest](https://docs.pytest.org/) - テスト

### コードフォーマット

ruff を使用してコードをフォーマットします。

```bash
make format
```

ruff による Lint チェックは次のコマンドで実行できます。

```bash
make lint
```

### Docker開発環境

このリポジトリには、Docker ベースの開発環境向けに `.devcontainer` 設定が含まれており、異なるマシン間でも一貫した開発環境を構築できます。セットアップ手順については、[起動方法](#起動方法)を参照してください。

## ライセンス

このプロジェクトは MIT ライセンスのもとで公開されています。詳細は [LICENSE](LICENSE) ファイルを参照してください。
