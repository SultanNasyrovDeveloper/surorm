# surorm Design Document

## Overview

`surorm` is a Python ORM and query builder for SurrealDB. It was extracted from a larger project and redesigned as a standalone library targeting Python 3.12+.

The design follows SQLAlchemy's expression API philosophy: models and fields are first-class expressions that compose into typed, immutable query builders. There is no Django-style manager pattern.

---

## Packaging

| Property | Value |
|---|---|
| PyPI name | `surorm` |
| Python | `>=3.12` (uses PEP 695 type syntax) |
| Build backend | Poetry 2.x |
| Version | `0.0.1` (pre-stable, breaking changes expected) |

**Dependencies:**
- `pydantic>=2.0` — model base and field validation
- `surrealdb>=1.0.0` — async WebSocket connection and `RecordID` type
- `requests>=2.0` *(optional, `pip install surorm[test]`)* — `SurrealConnectionTester` health checks

**CLI entry point:** `surorm` → `surorm.cli:main` (stub, not yet implemented — wired up so consuming projects won't need to update their dependency when the CLI lands)

---

## Public API

Consuming projects import from three levels:

```python
# Core — used in every model file
from surorm import Model, Relation, Field, Record, Session

# Statement builders — query API
from surorm.statements import Select, Create, Update, Delete, Relate
from surorm.statements import DefineTable, DefineField, DefineIndex

# SurrealDB data types
from surorm.types import String, Int, Float, Datetime, Duration, Array, Option

# Migrations
from surorm.migrations import MigrationOperation, PerformMigrationCommand
```

No wildcard re-exports from the top-level package.

---

## Resolved Design Decisions

These were decided before the refactoring began. Do not re-open them.

### Type class duality (5a)

`String`, `Datetime`, `Int`, `Float`, `Duration`, `Array`, `Option`, etc. serve **two roles on the same class**:

1. **Type marker** — passed as a class to `Field(String)` to attach the SurrealDB type name to the field schema. Accessed via the class attribute `String.name`.
2. **Value serializer** — instantiated with a value (`String("hello")`) and rendered via `.sql()` to produce a SurrealQL-compatible literal.

This duality is intentional. Do not split them.

### `Record` split into two classes (5b)

`Record` is split into two distinct classes:

- `RecordID(table, id_)` — a **value type**. Represents a concrete record reference, renders as `table:id`. Used anywhere a specific record needs to be referenced in a query.
- `Record(model_class)` — a **type annotation marker**. Used in `Annotated[User, Record(User)]` to declare that a field holds a record link to that model. Has no `sql()` value rendering.

The old single `Record(table, id_)` is renamed to `RecordID`. All existing code referencing `Record` as a value type must migrate to `RecordID`.

### `.where()` accumulation semantics (5c)

Each call to `.where()` on a statement **adds** conditions to the existing set. Multiple calls AND together:

```python
q = Select(...).from_(User).where(User.age > 18).where(User.name == 'Alice')
# → WHERE age > 18 AND name = 'Alice'
```

`WhereClause` holds a `tuple[Condition, ...]` (ordered, not a set). Conditions are rendered in the order they were added.

### No default RETURN clause (5d)

`Returnable` defaults to **no `RETURN` clause** (`_return = None`). SurrealDB returns the mutated record by default without needing an explicit `RETURN`. Users who want a specific return mode must call `.return_('before')`, `.return_('diff')`, etc. explicitly. `.return_(None)` also explicitly suppresses the clause.

### Hard API break — no compatibility shim (5e)

All statement classes will be converted to **frozen `@dataclass`** with `dataclasses.replace()`. This is a complete API break. No backward-compatibility wrappers, no deprecated aliases. The library is at `0.0.1` and breaking changes are expected.

---

## Model Definition

Fields use Python's `Annotated` form — the SurrealDB type is metadata attached to the Python type, not a default value. This keeps type checkers happy and enables reusable type aliases.

```python
from typing import Annotated
from surorm import Model, Field
from surorm.types import String, Int, Datetime

class User(Model):
    __table__ = "user"

    name: Annotated[str, Field(String)]
    age: Annotated[int, Field(Int)]
    created_at: Annotated[datetime, Field(Datetime)]
```

Reusable alias pattern:

```python
SurrealStr = Annotated[str, Field(String)]

class User(Model):
    __table__ = "user"
    name: SurrealStr
```

---

## Relations

Relations are separate from models — they are not declared as fields on the source model, mirroring how SurrealDB itself works.

```python
from surorm import Relation, Record, Field
from surorm.types import Datetime

class Likes(Relation):
    __table__ = "likes"

    in_: Annotated[User, Record(User)] = Field(alias="in")
    out: Annotated[Post, Record(Post)]
    created_at: Annotated[datetime, Field(Datetime)]
```

- `Record(Model)` is a type annotation marker for record links (see Resolved Design Decisions §5b). It is not `RecordID`.
- `in_` uses `alias="in"` because `in` is a Python reserved keyword
- `out` has no underscore — it is not a reserved word

---

## Graph Traversal

Graph traversal is first-class in the expression API. `User.likes` resolves via a two-step lookup on the model's metaclass:

1. If `likes` is a declared field on `User` → returns a `Column` expression (renders as `likes`)
2. If not → searches the global `Relation` registry for a `Relation` with `__table__ == "likes"` where `in_` type is `User` → returns a `Traversal` expression (renders as `->likes->post`)

This mirrors SurrealQL's own separation: field access and graph traversal live in different namespaces, so no name clash is possible.

```python
User.name            # declared field     → renders: name
User.likes           # registry lookup    → renders: ->likes->post
User.likes.title     # traversal + field  → renders: ->likes->post.title

Select((User.name, User.likes.title)).from_(User)
# SELECT name, ->likes->post.title FROM user
```

---

## Class Hierarchy

### Query Building

```
Renderable (ABC)                      # anything with .sql() → str
│
├── ClauseElement (ABC)               # any part of a query (not a full statement)
│   │
│   ├── Column                        # field reference: User.name
│   │   └── Traversal                 # graph path: User.likes.title
│   │
│   ├── Literal                       # wrapped Python value: "foo", 42, True
│   │
│   ├── Condition (ABC)               # boolean expression
│   │   ├── BinaryCondition           # User.age > 18
│   │   └── LogicalCondition          # cond1 & cond2 (AND), cond1 | cond2 (OR)
│   │
│   └── Clause (ABC)                  # a named part of a statement
│       ├── FromClause                # FROM user
│       ├── WhereClause               # WHERE age > 18 AND name = 'foo'
│       ├── OrderByClause             # ORDER BY name ASC
│       ├── LimitClause               # LIMIT 10
│       ├── StartClause               # START AT 40
│       └── FetchClause               # FETCH friend, posts
│
└── Statement (ABC)                   # top-level immutable query builder
    ├── Select
    ├── Create
    ├── Update
    ├── Delete
    ├── Relate
    ├── DefineTable
    ├── DefineField
    ├── DefineIndex
    └── Transaction
```

### ORM Layer

```
FieldDescriptor                       # class-level descriptor → Column on class access
ModelMeta (metaclass)                 # installs FieldDescriptors, builds Relation registry
Model (BaseModel + ModelMeta)
└── Relation (Model)                  # adds in_/out traversal support
```

### Execution Layer

```
Session                               # wraps AsyncWsSurrealConnection
└── Result                            # wraps raw response
    ├── .all()    → list[Model]
    ├── .first()  → Model | None
    └── .dicts()  → list[dict]
```

---

## Query Building Design

### Principles

- **Immutable builders** — every `Statement` method returns a new instance via `dataclasses.replace()`. The original is never mutated.
- **Distributed rendering** — each class owns its `.sql()` method. Statements delegate to clauses, clauses delegate to elements. No central compiler needed (surorm targets only SurrealDB).
- **Pure data containers** — nodes hold data only. All logic lives in `.sql()` and operator methods.
- `WhereClause` holds a `tuple[Condition, ...]` — ordered, not a set.

### Example

```python
@dataclass(frozen=True)
class Select(Statement):
    columns: tuple[ClauseElement, ...]
    from_clause: FromClause | None = None
    where_clause: WhereClause | None = None
    limit_clause: LimitClause | None = None
    fetch_clause: FetchClause | None = None

    def from_(self, table: type[Table] | str, only: bool = False) -> Select:
        name = table.__table__ if isinstance(table, type) else table
        return dataclasses.replace(self, from_clause=FromClause(name, only))

    def where(self, *conditions: Condition) -> Select:
        return dataclasses.replace(self, where_clause=WhereClause(conditions))

    def sql(self) -> str:
        parts = ['SELECT', ', '.join(c.sql() for c in self.columns)]
        if self.from_clause:
            parts.append(self.from_clause.sql())
        if self.where_clause:
            parts.append(self.where_clause.sql())
        if self.fetch_clause:
            parts.append(self.fetch_clause.sql())
        if self.limit_clause:
            parts.append(self.limit_clause.sql())
        return ' '.join(parts)
```

### Operator overloading on Column

```python
User.name == 'Alice'   # BinaryCondition(Column('name'), '=', Literal('Alice'))
User.age > 18          # BinaryCondition(Column('age'), '>', Literal(18))
cond1 & cond2          # LogicalCondition('AND', [cond1, cond2])
cond1 | cond2          # LogicalCondition('OR', [cond1, cond2])
```

---

## Session and Result

```python
# Session wraps the surrealdb connection directly
session = Session(connection)

# execute() returns a Result object
result = await session.execute(
    Select((User.name, User.age))
        .from_(User)
        .where(User.age > 18)
        .limit(10)
)

result.all()    # list[User] — deserializes to model instances
result.first()  # User | None
result.dicts()  # list[dict] — raw SurrealDB response
```

Deserialization is implicit: when a model class is involved in the query, `Result` knows the target type and deserializes automatically.

---

## Transactions

**Preferred — context manager:**

```python
async with session.transaction() as tx:
    await tx.execute(Create(User).set(name='Alice'))
    await tx.execute(Update(Account).set(balance=100))
# auto-commit on exit, auto-cancel on exception
```

**Legacy — kept without deprecation warning:**

```python
await session.execute(
    Transaction().perform(
        Create(User).set(name='Alice'),
        Update(Account).set(balance=100),
    )
)
```

---

## FETCH

`FETCH` resolves record links inline. The `Result` deserializes fetched fields into model instances.

```python
result = await session.execute(
    Select((User,)).from_(User).fetch(User.friend, User.posts)
)
# SELECT * FROM user FETCH friend, posts

users = result.all()
# users[0].friend is a User instance, not a RecordID
```

---

## Migrations

File-based, Django-style discovery. `PerformMigrationCommand` takes a `Session` and a `base_path` pointing to the project's app root. Each app has a `migrations/` subfolder with numbered files.

**Migration file shape:**

```python
# myapp/users/migrations/0001_initial.py
from surorm.migrations import MigrationOperation
from surorm.statements import DefineTable, DefineField, RemoveTable
from myapp.models import User

operations = [
    MigrationOperation(
        query=DefineTable(User).schemafull(True),
        reverse=RemoveTable(User),
    ),
    MigrationOperation(
        query=DefineField(User.name).type(String),
        reverse=RemoveField(User.name),
    ),
]
```

**Running migrations:**

```python
command = PerformMigrationCommand(session=session, base_path='./apps')
await command.upgrade()
await command.downgrade(app='users', migration_number='0001')
```

CLI commands for migrations are planned but not yet implemented.

---

## LIVE SELECT

Deferred — the design depends on how the `surrealdb` Python SDK exposes streaming. Placeholder API:

```python
# Future — not in v0.x
async for event in session.live(Select((User,)).from_(User)):
    print(event)  # CREATE / UPDATE / DELETE change event
```

---

## Configuration

`SurrealConfig` is a plain Pydantic `BaseModel` — a convenience utility, not a required part of the API. Connection setup is the consuming project's responsibility. `pydantic-settings` is not a dependency.

```python
# Consuming project configures the connection directly
conn = await SurrealDB("ws://localhost:8000")
session = Session(conn)

# Optional convenience
from surorm.core import SurrealConfig, SurrealConnectionTester
config = SurrealConfig(name="mydb", host="localhost", port=8000)
await SurrealConnectionTester(config).wait()
```

---

## Implementation Plan

The codebase was extracted from a larger project. The code exists but diverges from this design in three critical ways that must be resolved before the library is usable:

1. **Mutable builders** — `Select` and other statements use `list.append` on instance state. Design requires immutable frozen dataclasses with `dataclasses.replace()`.
2. **No expression layer** — `User.name` does not return a `Column`. There is no `ClauseElement`, `Column`, `Traversal`, `Literal`, `Condition`, `BinaryCondition`, `LogicalCondition`, or `Clause` hierarchy.
3. **No `Session` / `Result`** — `Manager` exists but is a raw query wrapper with no typed deserialization, no transaction context manager, and no `Result.all()` / `.first()` / `.dicts()`.
4. **No `ModelMeta` / `FieldDescriptor`** — the metaclass that installs field descriptors and builds the `Relation` registry is not implemented.

The work is split into five sequential phases. Each phase depends on the previous.

---

### Phase 1 — Core Expression Layer

Build the `ClauseElement` tree from scratch inside `surorm/expressions/` (new subpackage):

- `ClauseElement` ABC extending `Renderable`
- `Column` with full operator overloading (`==`, `!=`, `>`, `>=`, `<`, `<=`, `&`, `|`)
- `Traversal(Column)` for graph paths (`->likes->post.title`)
- `Literal` wrapping Python values (`str`, `int`, `float`, `bool`, `None`)
- `BinaryCondition(Condition)` — `Column op Literal`
- `LogicalCondition(Condition)` — `AND` / `OR` over a tuple of `Condition`
- Clause classes: `FromClause`, `WhereClause`, `OrderByClause`, `LimitClause`, `StartClause`, `FetchClause`

**Files to keep as-is:** `surorm/base.py` (`Renderable`, `DataType`, `Function`), `surorm/functions/`, `surorm/data_model/`, `surorm/operators/`.

---

### Phase 2 — ORM Layer

Wire the expression layer into model definitions:

- `FieldDescriptor` — Python descriptor; returns a `Column` on class attribute access, stores value normally on instance access
- `ModelMeta` metaclass — scans `Annotated` fields on class creation, installs `FieldDescriptor` for each, maintains a global `Relation` registry
- `Model(BaseModel, metaclass=ModelMeta)` — rename `__table_name__` → `__table__`
- `Relation(Model)` — registers itself in the `Relation` registry; adds `in_` / `out` traversal support
- `Record(Model)` — SurrealDB record link type, usable as `Annotated[User, Record(User)]`

**Files to update:** `surorm/orm/models.py`, `surorm/orm/field.py`.

---

### Phase 3 — Statement Refactor

Convert every `Statement` subclass to a frozen `@dataclass`. No more mutable instance lists.

Statements to refactor (all in `surorm/statements/`):

| Statement | Key clauses |
|---|---|
| `Select` | `columns`, `from_clause`, `where_clause`, `order_by_clause`, `limit_clause`, `start_clause`, `fetch_clause` |
| `Create` | `table`, `set_clause`, `return_clause` |
| `Update` | `table`, `set_clause`, `where_clause`, `return_clause` |
| `Delete` | `table`, `where_clause`, `return_clause` |
| `Relate` | `in_`, `relation`, `out`, `set_clause` |
| `DefineTable` | `table`, `schemafull`, `permissions` |
| `DefineField` | `field`, `table`, `type_`, `value`, `assert_` |
| `DefineIndex` | `name`, `table`, `fields`, `unique` |
| `Transaction` | `statements` tuple |

Each builder method returns `dataclasses.replace(self, ...)`. The original instance is never mutated.

---

### Phase 4 — Execution Layer

Replace `Manager` with `Session` and `Result`:

- `Session(connection: AsyncWsSurrealConnection)`
  - `async execute(stmt: Statement) -> Result`
  - `transaction()` — async context manager; auto-commits on exit, auto-cancels on exception
- `Result`
  - `.all() -> list[Model]` — deserializes to model instances when a model is in scope
  - `.first() -> Model | None`
  - `.dicts() -> list[dict]` — raw SurrealDB response

Deserialization is implicit: `Select` tracks its target model; `Result` uses it to call `Model.model_validate()`.

**File to replace:** `surorm/orm/managers.py` → `surorm/core/session.py` + `surorm/core/result.py`.

---

### Phase 5 — Public API Cleanup

- Rewrite `surorm/__init__.py` — explicit named exports only, no wildcard re-exports
- Verify `surorm/types.py` exports `String`, `Int`, `Float`, `Datetime`, `Duration`, `Array`, `Option`
- Verify `surorm/migrations/` aligns with the migration file shape described above
- Verify `surorm/core/` exports `SurrealConfig`, `SurrealConnectionTester`
- Wire `surorm/statements/__init__.py` to export only the public statement classes

---

### What is preserved across all phases

| Path | Status |
|---|---|
| `surorm/base.py` | Keep — `Renderable`, `DataType`, `Function` ABCs |
| `surorm/orm/field.py` | Keep — `Field()` wrapping pydantic with `surreal_type` metadata |
| `surorm/core/settings.py` | Keep — `SurrealConfig` |
| `surorm/core/tester.py` | Keep — `SurrealConnectionTester` |
| `surorm/functions/` | Keep — SurrealDB built-in functions |
| `surorm/data_model/` | Keep — datetime, number, object, record, geometry types |
| `surorm/migrations/` | Keep — `MigrationOperation`, `PerformMigrationCommand` |