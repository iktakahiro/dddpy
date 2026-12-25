# Python DDD & Onion-Architecture Example and Techniques

[![A workflow to run test](https://github.com/iktakahiro/dddpy/actions/workflows/test.yaml/badge.svg)](https://github.com/iktakahiro/dddpy/actions/workflows/test.yaml)
[![Ask DeepWiki](https://deepwiki.com/badge.svg)](https://deepwiki.com/iktakahiro/dddpy)

[English](README.md) | 日本語

* Go実装版: [oniongo](https://github.com/iktakahiro/oniongo)
* Rust実装版: [dddrs](https://github.com/iktakahiro/dddrs)

**注意**: このリポジトリは「PythonのWebアプリケーションでDDDアーキテクチャを実装する方法」を説明するためのサンプルです。参考として使用する場合は、本番環境にデプロイする前に認証とセキュリティの実装を追加してください。

* DeepWiki powered by Devin: <https://deepwiki.com/iktakahiro/dddpy>
* ブログ記事: [Python DDD オニオンアーキテクチャ](https://iktakahiro.dev/python-ddd-onion-architecture)

## 技術スタック

* [FastAPI](https://fastapi.tiangolo.com/)
* [SQLAlchemy](https://www.sqlalchemy.org/)
  * [SQLite](https://www.sqlite.org/index.html)
* [uv](https://github.com/astral-sh/uv)
* [Docker](https://www.docker.com/)

## 前提条件

* Python 3.13 以上
* [uv](https://github.com/astral-sh/uv) - Pythonパッケージインストーラー＆リゾルバー

## プロジェクトのセットアップ

1. uvを使用して依存関係をインストールします：

```bash
make install
```

2. Webアプリケーションを実行します：

```bash
make dev
```

## ソフトウェアアーキテクチャ

このリポジトリのソフトウェアアーキテクチャは、[オニオン・アーキテクチャ](https://jeffreypalermo.com/2008/07/the-onion-architecture-part-1/)に基づいています。

オニオン・アーキテクチャを実践するためのディレクトリ構造に正解はありませんが、このリポジトリでは次のようなディレクトリ構造を採用しています：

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

### ドメイン層

ドメイン層には、コアとなるビジネスロジックとルールが含まれています。主に以下の要素で構成されています：

1. エンティティ
2. 値オブジェクト
3. リポジトリインターフェース

このプロジェクトでの各コンポーネントの実装は以下の通りです：

#### 1. エンティティ

エンティティは一意の識別子を持つドメインモデルです。このプロジェクトでは、`Todo`クラスがエンティティとして実装されています：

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

エンティティの主な特徴：

* 一意の識別子（`id`）を持つ
* 状態を変更できる（例: `update_title`, `update_description`, `start`, `complete` メソッド）
* 自身のライフサイクルルールを保証する（例: `start` や `complete` は不正な状態遷移に対してドメインエラーを送出する）
* 識別子によって同一性が決定される（`__eq__`メソッドの実装）
* ファクトリメソッド（例: `create`）を通じて生成されることがある

このプロジェクトでは、インスタンスの同一性を `id` のみによって判断するため、`__eq__` メソッドを以下のように実装しています。

```python
def __eq__(self, obj: object) -> bool:
    if isinstance(obj, Todo):
        return self.id == obj.id
    return False
```

この実装のポイント：

* 同一性は識別子（`id`）のみによって判断される
* `isinstance`チェックによる型安全性が確保されている

#### 2. 値オブジェクト

値オブジェクトは識別子を持たない不変のドメインモデルです。このプロジェクトでは、以下のような値オブジェクトを実装しています：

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

値オブジェクトの主な特徴：

* `@dataclass(frozen=True)`による不変性の保証
* 値の検証ロジックを含む（`__post_init__`）
* 識別子を持たない
* すべての値の内容によって同一性が決定される

#### 3. リポジトリインターフェース

リポジトリはエンティティの永続化を担当する抽象化レイヤーです。このプロジェクトでは`TodoRepository`インターフェース（ポート）を `typing.Protocol`（[PEP 544](https://peps.python.org/pep-0544/)）で次のように定義しています：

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

リポジトリの主な特徴：

* エンティティの永続化を抽象化する

##### なぜ `ABC` ではなく `Protocol` なのか

このプロジェクトでは、リポジトリ・ユースケースを含むすべてのインターフェース（ポート）を `abc.ABC` + `@abstractmethod` ではなく `typing.Protocol` で定義しています。

| 観点 | `ABC` + `@abstractmethod` | `typing.Protocol` |
| --- | --- | --- |
| 型付けの方式 | 名前的（継承が必要） | 構造的（メソッドの形が合えば適合） |
| 違反の検出タイミング | 実行時（インスタンス生成時に `TypeError`） | 静的チェック（Pyrefly などの型チェッカー） |
| アダプタ側の依存 | 抽象クラスの import と継承が必須 | 不要（明示的に継承することもできる） |
| テスト用 fake | 継承が必要 | 形が合えばそのまま使える |
| 共通実装の提供 | できる（テンプレートメソッドなど） | 基本的に不向き |

CI で Pyrefly を回しているため、`Protocol` でも契約の強制力は `ABC` と同等以上です。`ABC` は「実行時に強制したい」「共通実装を持たせたい」ときの選択肢と位置づけています。

純粋に構造的な `Protocol` には、アダプタが契約からずれていても、ポートの型として使う箇所（DI の組み立て箇所など）でしか検出されないという弱点があります。そこでこのプロジェクトでは、実装クラスが **Protocol を明示的に import して継承** し、実装したメソッドに `typing.override`（[PEP 698](https://peps.python.org/pep-0698/)）を付ける方式に統一しています：

```python
from typing import override

from dddpy.domain.todo.repositories import TodoRepository


class TodoRepositoryImpl(TodoRepository):
    @override
    def save(self, todo: Todo) -> None: ...
```

この方式では、実装クラスの定義箇所でシグネチャの不一致が報告され、Protocol に存在しないメソッドへの `@override` も検出され、未実装のメンバーが残ったクラスはインスタンス化できなくなります。

### インフラ層

インフラ層はドメイン層で定義されたインターフェースを実装します。主に以下の要素で構成されています：

1. データベース設定
2. リポジトリの実装
3. 外部サービスとの統合
4. 依存性注入（DI）の設定

この層は、ドメイン層で定義された抽象化の具象実装を提供し、関心の明確な分離を維持しながら、アプリケーションが外部リソースと相互作用できるようにします。

#### 1. リポジトリの実装

リポジトリの実装は、次のように行います：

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

リポジトリインターフェースとは異なり、インフラ層の実装コードには、特定の技術（この例ではSQLite）に依存する詳細が含まれていても問題ありません。むしろ、抽象的なインターフェース定義にとらわれすぎず、具体的な技術名をディレクトリ名（例: `sqlite`）やクラス名に含めることで、その実装がどの技術に基づいているかを明確にすることが推奨されます。

#### 2. Data Transfer Object (DTO)

オニオンアーキテクチャでは、内側のレイヤー（ドメイン層）は外側のレイヤー（インフラ層、プレゼンテーション層）に依存しません。そのため、レイヤー間でデータをやり取りする際に、特定のレイヤーの詳細（例えば、インフラ層のデータベースモデル）が他のレイヤーに漏れ出ないように、オブジェクトの変換が必要になることがあります。この変換の役割を担うのがData Transfer Object（DTO）です。DTOは、レイヤー間でデータを転送するために使用されるシンプルなオブジェクトです。

`TodoDTO` クラスの例を以下に示します。これは SQLAlchemy のモデル（`Base` を継承）であり、ドメインエンティティ (`Todo`) との間で相互変換を行うメソッド (`to_entity`, `from_entity`) を持ちます。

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

データベースから取得した `TodoDTO` オブジェクト（SQLAlchemyに依存）を、ドメイン層の `Todo` エンティティに変換してからユースケース層に返すことで、ユースケース層がインフラストラクチャ層の詳細に依存することを防ぎます。これにより、リポジトリインターフェースで定義された戻り値の型（`Todo` エンティティ）との整合性も保たれます。

#### 3. 依存性注入（Dependency Injection）

このプロジェクトでは、FastAPIの依存性注入システムを使用してレイヤー間の依存関係を管理しています。DI設定は `infrastructure/di/injection.py` モジュールに集約されています：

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

このアプローチの主な利点：

* **ライフサイクル管理**: 関数スコープを使い、FastAPI がレスポンスを送信する前にトランザクションをコミットまたはロールバックするため、コミットに失敗した書き込みを成功として返さない。
* **テスタビリティ**: 依存関係をテストで簡単にモック化または置き換えることができる
* **疎結合**: プレゼンテーション層は実装ではなくユースケースインターフェースにのみ依存する
* **単一責任**: 各依存性プロバイダーは明確な単一の目的を持つ

### ユースケース層

ユースケース層には、アプリケーション固有のビジネスルールが含まれています。主に以下の要素で構成されています：

1. ユースケースの実装
2. ユースケースに関係するエラーハンドリング

このプロジェクトでは、「1つのユースケースに1つのパブリックメソッド」というルールを採用し、各ユースケースを単一の`execute`メソッドを持つ独立したクラスとして実装しています。実装例は以下の通りです：

#### 1. ユースケースインターフェースと実装

各ユースケースは以下の構造に従います：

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

ユースケースの主な特徴：

* ユースケースごとに1つのクラスを用意
* 単一責任の原則に従う設計
* インターフェースは `typing.Protocol` で定義し、実装クラスが明示的に継承する

#### 2. エラーハンドリング

ライフサイクルに関するルール（例: 完了済みのTodoは開始できない）は `Todo` エンティティが保持し、不正な状態遷移に対してドメイン固有のエラーを送出します。ユースケースはエンティティの存在確認（存在しない場合は `TodoNotFoundError` を送出）とメソッド呼び出し・保存のみを行い、発生したドメインエラーはそのままプレゼンテーション層へ伝播させます：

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

### プレゼンテーション層

プレゼンテーション層はHTTPリクエストとレスポンスを処理します。主に以下の要素で構成されています：

1. FastAPIルートハンドラ
2. リクエスト/レスポンスモデル
3. 入力検証ロジック

ハンドラは`presentation/api`ディレクトリに配置され、アプリケーションのAPI層を形成します。各ドメイン（例：`todo`）は独自のハンドラ、スキーマ、エラーメッセージ定義を持っています。

## 起動方法

### オプション1: ローカル開発

1. Python 3.13以上とuvがインストールされていることを確認
2. このリポジトリをクローン
3. `make install`を実行して依存関係をインストール
4. `make dev`を実行して開発サーバーを起動
5. APIドキュメントにアクセス：[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### オプション2: Dev Container（VSCode）

1. VSCodeでこのリポジトリをクローンして開く
2. [Dev Containers拡張機能](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)をインストール
3. コマンドパレット（Cmd/Ctrl+Shift+P）を開き「Dev Containers: Reopen in Container」を選択
4. コンテナのビルドが完了したら、ターミナルで`make dev`を実行
5. APIドキュメントにアクセス：[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

![OpenAPI Doc](./screenshots/openapi_doc.png)

### RESTful APIのサンプルリクエスト

* 新しいTodoを作成する：

```bash
curl --location --request POST 'localhost:8000/todos' \
--header 'Content-Type: application/json' \
--data-raw '{
    "title": "Implement DDD architecture",
    "description": "Create a sample application using DDD principles"
}'
```

* POSTリクエストのレスポンス：

```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Implement DDD architecture",
    "description": "Create a sample application using DDD principles",
    "status": "not_started",
    "created_at": 1614007224642,
    "updated_at": 1614007224642
}
```

* Todoを取得する：

```bash
curl --location --request GET 'localhost:8000/todos'
```

* GETリクエストのレスポンス：

```json
[
    {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "title": "Implement DDD architecture",
        "description": "Create a sample application using DDD principles",
        "status": "not_started",
        "created_at": 1614006055213,
        "updated_at": 1614006055213
    }
]
```

* Todoを開始する：

```bash
curl --location --request PATCH 'localhost:8000/todos/550e8400-e29b-41d4-a716-446655440000/start'
```

* Todoを完了する：

```bash
curl --location --request PATCH 'localhost:8000/todos/550e8400-e29b-41d4-a716-446655440000/complete'
```

* Todoを更新する：

```bash
curl --location --request PUT 'localhost:8000/todos/550e8400-e29b-41d4-a716-446655440000' \
--header 'Content-Type: application/json' \
--data-raw '{
    "title": "更新されたタイトル",
    "description": "更新された説明"
}'
```

* Todoを削除する：

```bash
curl --location --request DELETE 'localhost:8000/todos/550e8400-e29b-41d4-a716-446655440000'
```

## 開発

### テストの実行

```bash
make test
```

このコマンドは、Pyreflyによる型チェックとpytestによるユニットテストの両方を実行します。

### コードの品質について

このプロジェクトでは、コード品質を維持するために以下のツールを使用しています：

* [Pyrefly](https://pyrefly.org/) - 静的型チェック
* [ruff](https://github.com/astral-sh/ruff) - Linter と Formatter
* [pytest](https://docs.pytest.org/) - テスト

### コードフォーマット

ruffを使用してコードをフォーマットします：

```bash
make format
```

### Docker開発環境

このプロジェクトには、Dockerベースの開発環境用の`.devcontainer`設定が含まれています。これにより、異なるマシン間で一貫した開発環境を確保できます。セットアップ手順については[起動方法](#起動方法)を参照してください。

## ライセンス

このプロジェクトはMITライセンスのもとで公開されています。詳細は[LICENSE](LICENSE)ファイルを参照してください。
