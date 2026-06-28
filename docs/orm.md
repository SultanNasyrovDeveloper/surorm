# surorm ORM Design

Decisions finalized in the June 2026 design session.
For query builder and statement architecture see `docs/design.md`.

---

## 1. DataType System

### 1.1 Interface

Every `DataType` subclass must implement:

```python
class DataType(Renderable, ABC):
    name: str  # SurrealDB type name — 'string', 'int', etc.

    @classmethod
    @abstractmethod
    def to_surreal(cls, value) -> str:
        """Convert a Python value → SurrealQL literal string."""

    @classmethod
    @abstractmethod
    def to_python(cls, raw):
        """Convert a raw SurrealDB response value → Python type."""

    @classmethod
    def validate(cls, value):
        """Validate and coerce. Raises ValueError on failure.
        Returns the (possibly transformed) value. Default: identity."""
        return value

    def sql(self) -> str:
        return type(self).to_surreal(self)
```

**Key rules:**
- `to_surreal` is a classmethod — callable without instantiation, used by the query builder and schema generation
- `sql()` delegates to `to_surreal(self)` — works because types extend Python built-ins and `self` IS the value
- `validate` coerces-and-returns, not just raises — it can normalize (e.g. `.lower().strip()`)
- `validate` is called in `__new__` and hooked into pydantic's `validate_assignment` — runs on every field set

`str.__new__` / `int.__new__` are C-level and do not call Python hooks automatically. Every DataType subclass that extends a Python built-in must call `cls.validate(value)` explicitly in its own `__new__`:

```python
class String(str, DataType):
    name = 'string'

    def __new__(cls, value):
        value = cls.validate(value)   # explicit — str.__new__ will not call this
        return str.__new__(cls, value)
```

Custom subclasses like `Email(String)` inherit this `__new__` and get validation for free as long as they only override `validate`.

### 1.2 Built-in Types

Primitive types extend both a Python built-in and `DataType`. The value stored in a model field IS an instance of the type — no wrapper, no `.value` attribute.

| surorm type | Extends            | SurrealDB type | SQON example              |
|---|---|---|---|
| `String`    | `str`              | `string`       | `"hello"`                 |
| `Int`       | `int`              | `int`          | `42`                      |
| `Float`     | `float`            | `float`        | `3.14f`                   |
| `Decimal`   | `decimal.Decimal`  | `decimal`      | `3.14dec`                 |
| `Boolean`   | `bool`             | `bool`         | `true`                    |
| `Datetime`  | `datetime.datetime`| `datetime`     | `d"2024-01-15T09:30:00Z"` |
| `Duration`  | `datetime.timedelta`| `duration`    | `1h30m`                   |
| `Bytes`     | `bytes`            | `bytes`        | `b"48656C6C6F"`           |
| `Array`     | `list`             | `array`        | `[1, 2, 3]`               |
| `Set`       | `set`              | `set`          | `{1, 2, 3}`               |
| `Object`    | `dict`             | `object`       | `{ name: "Jane" }`        |

**Notes on specific primitive types:**

- `Boolean` extends `bool`, which is itself a subclass of `int`. `isinstance(Boolean(True), int)` is `True` — avoid arithmetic on Boolean values.
- `Duration` extends `timedelta`. `to_surreal` converts total seconds to SurrealDB's unit string (e.g. `timedelta(hours=1, minutes=30)` → `"1h30m"`). `to_python` parses the SurrealDB duration string back to `timedelta` by summing unit segments.

Types without a suitable Python built-in stay standalone:

| surorm type | Extends    | SurrealDB type | SQON example           |
|---|---|---|---|
| `RecordID`  | `str`      | `record`       | `user:alice`           |
| `UUID`      | `str`      | `uuid`         | `u"01924b3c-..."`      |
| `File`      | `String`   | `file`         | `f"bucket:/path/file"` |
| `Range`     | `DataType` | `range`        | `0..10`, `0..=10`      |
| `Null`      | `DataType` | `null`         | `null`                 |

`Literal` (SurrealDB type unions like `"active" | "inactive"`) is deferred — design TBD.

### 1.3 RecordID

`RecordID` extends `str` — it IS the `table:id` string at runtime. This means RecordIDs are comparable with strings, usable anywhere a string is expected, and have no separate `.value` attribute.

```python
class RecordID(str, DataType):
    name = 'record'

    def __new__(cls, table: str, id_: str):
        instance = str.__new__(cls, f'{table}:{id_}')
        instance._table = table
        instance._id = id_
        return instance

    @property
    def table(self) -> str:
        return self._table

    @property
    def id_(self) -> str:
        return self._id

    @classmethod
    def parse(cls, raw: str) -> 'RecordID':
        """Construct from a single 'table:id' string."""
        table, id_ = raw.split(':', 1)
        return cls(table, id_)
```

Usage:

```python
rid = RecordID('user', 'alice')
str(rid)       # 'user:alice'
rid.table      # 'user'
rid.id_        # 'alice'
rid == 'user:alice'  # True — it IS a str
```

`to_python` handles multiple input formats from the SurrealDB SDK: plain strings (via `RecordID.parse()`), dicts `{"tb": ..., "id": ...}`, and SDK RecordID objects.

### 1.4 UUID

`UUID` extends `str` with the UUID string as its value. `to_surreal` wraps it in the `u"..."` SurrealDB UUID literal prefix.

```python
UUID.to_surreal('01924b3c-f1a2-7e3d-a001-2f4b8c9d0e1f')
# → u"01924b3c-f1a2-7e3d-a001-2f4b8c9d0e1f"
```

`validate` normalizes the UUID string via `uuid.UUID(value)`.

### 1.5 File

`File` extends `String` with file reference validation. SQON prefix: `f"..."`.

```python
class File(String):
    name = 'file'

    @classmethod
    def validate(cls, value: str) -> str:
        if '://' not in value and ':/' not in value:
            raise ValueError(f'Invalid file reference: {value!r}')
        return value

    @classmethod
    def to_surreal(cls, value: str) -> str:
        escaped = value.replace('"', '\\"')
        return f'f"{escaped}"'
```

### 1.6 Bytes

`Bytes` extends `bytes`. SQON format is hex-encoded: `b"48656C6C6F"`.

```python
Bytes.to_surreal(b'Hello')  # → b"48656C6C6F"
```

### 1.7 Set

`Set[T]` extends Python's `set`. Automatically deduplicates and sorts values in SurrealDB.
Always use `Set[T]` — never use `set[T]` directly in model annotations.

```python
tags: Set[String]    # → set<string>
```

**SQON rendering:** SurrealDB requires a trailing comma for empty and single-element set literals. `Set.to_surreal` must handle all three cases:

| Elements | SQON output |
|---|---|
| 0 | `{,}` |
| 1 | `{"python",}` |
| 2+ | `{"python", "surrealdb"}` |

### 1.8 Range

`Range` has no Python built-in to extend. Supports all SurrealDB range boundary variants.

```python
Range(start=0, end=10)                  # 0..10  (inclusive start, exclusive end)
Range(start=0, end=10, end_inclusive=True)  # 0..=10
Range(start=0, end=10, start_exclusive=True, end_inclusive=True)  # 0>..=10
Range(start=5)                          # 5..   (unbounded above)
Range(end=10)                           # ..10  (unbounded below)
Range()                                 # ..    (fully unbounded)
```

`Range` is primarily used in query expressions and `RecordID` range selects, not as a stored field type.

### 1.9 Array

`Array[T]` has custom `to_surreal` logic — each element is serialized using the inner type's `to_surreal`. Always use `Array[T]` — never `list[T]` in model annotations.

```python
Array[String].to_surreal(['a', 'b'])  # '["a", "b"]'
Array[Int].to_surreal([1, 2, 3])      # '[1, 2, 3]'
```

Schema generation: `Array[String]` → `array<string>`.

### 1.10 Option

`Option[T]` marks a field nullable (`option<T>`). Never instantiated — field holds `T | None` at runtime.

```python
bio: Option[String]    # → option<string>
                       # user.bio is String | None at runtime
```

### 1.11 Custom Value Objects

Extend any built-in DataType to create domain value objects. Override `validate` for invariants. Add domain methods — the object IS the Python value.

```python
class Email(String):
    name = 'string'

    @classmethod
    def validate(cls, value: str) -> str:
        value = value.strip().lower()
        if '@' not in value:
            raise ValueError(f'Invalid email: {value!r}')
        return value

    @property
    def domain(self) -> str:
        return self.split('@')[1]


class Money(Float):
    name = 'float'

    @classmethod
    def validate(cls, value: float) -> float:
        if value < 0:
            raise ValueError('Amount cannot be negative')
        return round(value, 2)

    def __add__(self, other: 'Money') -> 'Money':
        return Money(float(self) + float(other))

    def __str__(self) -> str:
        return f'${float(self):.2f}'
```

`to_surreal` and `to_python` are inherited. Only override when the subclass has a different wire format than the parent.

```python
user.email              # Email('alice@example.com')
user.email.domain       # 'example.com'
user.email.upper()      # 'ALICE@EXAMPLE.COM'  — inherited str method
account.balance + Money(50)  # Money(150.0)
```

### 1.12 Cast

SurrealDB supports explicit type casting: `<string>someValue`. The `cast()` utility returns a `CastExpression` renderable for use in query builders.

```python
from surorm import cast

cast(String, User.name)    # renders: <string>name
cast(Int, User.score)      # renders: <int>score
cast(String, '42')         # renders: <string>"42"
```

`cast()` is a standalone function, not a DataType method. It produces a `CastExpression(type_, expr)` that implements `Renderable`.

### 1.13 Pydantic v2 Integration

Primitive DataType subclasses (`String`, `Int`, `Float`, etc.) extend Python built-ins. Pydantic v2 validates them natively — no custom schema needed.

Generic types require explicit Pydantic v2 integration:

| Type | Mechanism | Pydantic core schema |
|---|---|---|
| `Option[T]` | `__class_getitem__` returns `Optional[T]` | `union_schema([T, none_schema()])` — Pydantic handles natively |
| `Array[T]` | `__class_getitem__` returns a parameterized subclass with `__get_pydantic_core_schema__` | `list_schema(items_schema=T_schema)` |
| `Set[T]` | Same as `Array[T]` | `set_schema(items_schema=T_schema)` |
| `RecordLink[T]` | `__get_pydantic_core_schema__` on the class | `union_schema([RecordID_schema, T_schema])` |

`EmbeddedModel` subclasses are standard Pydantic `BaseModel` subclasses — Pydantic generates their core schema automatically from their field annotations.

---

## 2. Model Definition

### 2.1 Annotation Rule

Only surorm `DataType` subclasses are valid in model field annotations. Raw Python types are not valid.

```python
# correct
name: String
tags: Array[String]
bio: Option[String]
ids: Set[RecordID]

# wrong
name: str
tags: list[str]
bio: str | None
```

### 2.2 Field()

`Field()` is a thin wrapper around pydantic's `Field()`. `ModelMeta` reads the surorm type from the annotation — `Field()` no longer takes a type argument.

```python
from surorm import Field

name: String = Field(default='anonymous')
email: Email = Field(alias='user_email')

# future options (not yet implemented)
email: Email = Field(index=True, unique=True)
score: Int = Field(assert_='$value > 0')
```

### 2.3 Model

```python
from surorm import Model, Field
from surorm.data_model import String, Int, Datetime, Array, Option


class User(Model):
    __table__ = 'user'

    name: String
    age: Int
    email: Email
    tags: Array[String]
    bio: Option[String]
    created_at: Datetime
```

`id: RecordID | None` is auto-declared on every `Model`. Never declare it yourself. It is `None` for new (unsaved) records and set by SurrealDB on creation.

### 2.4 Dirty Tracking

Every `Model` snapshots its state in `model_post_init`. Pydantic's `validate_assignment = True` ensures validators run on every attribute assignment.

```python
user = await repo.get(user_id)

user.is_dirty()         # False
user.name = 'Bob'
user.is_dirty()         # True
user.changed_fields()   # {'name': 'Bob'}

await repo.save(user)   # UPDATE user SET name = 'Bob' WHERE id = ...
user.is_dirty()         # False — snapshot reset by repo after save
```

`Model` provides:

```python
_SNAPSHOT_EXCLUDE = frozenset({'id'})


class Model(BaseModel):
    model_config = ConfigDict(validate_assignment=True)

    _original: dict = PrivateAttr(default_factory=dict)

    def model_post_init(self, __context) -> None:
        self._original = self.model_dump(exclude=_SNAPSHOT_EXCLUDE)

    def changed_fields(self) -> dict:
        current = self.model_dump(exclude=_SNAPSHOT_EXCLUDE)
        return {k: v for k, v in current.items() if v != self._original.get(k)}

    def is_dirty(self) -> bool:
        return bool(self.changed_fields())

    def reset_snapshot(self) -> None:
        self._original = self.model_dump(exclude=_SNAPSHOT_EXCLUDE)
```

`id` is excluded from dirty tracking via `_SNAPSHOT_EXCLUDE` — without this, `id` would always appear in `changed_fields()` after a CREATE (going from `None` to a `RecordID`).

---

## 3. Embedded Models

`EmbeddedModel` is for typed nested documents stored inline in a parent record. No `__table__`, no `id`, no dirty tracking.

```python
from surorm import EmbeddedModel
from surorm.data_model import String, Option


class Address(EmbeddedModel):
    street: String
    city: String
    country: String


class User(Model):
    __table__ = 'user'
    name: String
    address: Option[Address]
```

`ModelMeta` detects `EmbeddedModel` subclasses in annotations by inspecting each field's resolved type:
- For bare annotations (`address: Address`) — check `issubclass(annotation, EmbeddedModel)`.
- For wrapped annotations (`address: Option[Address]`) — unwrap the `Option` parameter first via `get_args(annotation)[0]`, then perform the same check.

`EmbeddedModel.to_surreal` renders as a SurrealQL object literal.

---

## 4. Record Links

`RecordLink[T]` declares a field that stores a reference to another model. Holds `RecordID` at rest, full model instance after `FETCH`.

```python
from surorm import RecordLink

class Post(Model):
    __table__ = 'post'
    title: String
    author: RecordLink[User]

class User(Model):
    __table__ = 'user'
    name: String
    pinned_post: RecordLink[Post]
    recent_posts: Array[RecordLink[Post]]
```

Without FETCH — field holds `RecordID`:

```python
result = await session.execute(Select(User).from_(User))
user.pinned_post    # RecordID('post', 'abc123')
```

With FETCH — field holds model instance:

```python
result = await session.execute(
    Select(User).from_(User).fetch(User.pinned_post)
)
user.pinned_post    # Post(title='Hello', ...)
```

`RecordLink` handles `RecordID | T` union in `__get_pydantic_core_schema__`. No separate `Relationship()` needed.

---

## 5. Graph Relations

```python
from surorm import Relation, RecordLink, Field
from surorm.data_model import Datetime


class Likes(Relation):
    __table__ = 'likes'
    in_: RecordLink[User] = Field(alias='in')
    out: RecordLink[Post]
    created_at: Datetime
```

Class-level attribute access resolves via `ModelMeta.__getattr__` — no declaration on the source model needed:

```python
User.likes               # Traversal → ->likes->post
User.likes.title         # ->likes->post.title

Select((User.name, User.likes.title)).from_(User)
# SELECT name, ->likes->post.title FROM user
```

**Resolution algorithm in `ModelMeta.__getattr__(cls, name)`:**

1. Search `_RELATION_REGISTRY` for a `Relation` subclass `R` where `R.__table__ == name` and the `RecordLink` target of `R.in_` is `cls` (i.e. `get_args(R.__annotations__['in_'])[0] is cls`).
2. Extract the target model `T` from `out`'s annotation: `T = get_args(R.__annotations__['out'])[0]`.
3. Return `Traversal(source=cls, relation=R, target=T)`, which renders as `->{name}->{T.__table__}`.

If no matching relation is found, raise `AttributeError` as normal.

---

## 6. Repository

`Repository[M]` replaces `Manager`. It wraps a `Session`, which in turn wraps the raw SurrealDB async connection.

```python
from surorm import Repository, Session

session = Session(connection)

class UserRepository(Repository[User]):
    pass

repo = UserRepository(session)
```

Use `Repository` for CRUD on a specific model. Use `session.execute(stmt)` directly for queries that span multiple models or require `.fetch()` traversals — it returns a `Result` (see §8).

### Methods

**`get(id: RecordID) -> M | None`** — fetches one record, snapshots it.

**`list_(**filters) -> list[M]`** — fetches many records with optional equality filters.

```python
users = await repo.list_()
adults = await repo.list_(age=30)
```

**`save(model: M) -> M`** — smart dispatch: `id is None` → CREATE, else → UPDATE via `changed_fields()`. Calls `reset_snapshot()` on success.

```python
# CREATE
user = User(name='Alice', age=30, email='alice@example.com', ...)
saved = await repo.save(user)
saved.id    # RecordID('user', 'abc123')

# UPDATE — only changed fields
user = await repo.get(user_id)
user.name = 'Bob'
await repo.save(user)
# UPDATE user SET name = 'Bob' WHERE id = user:alice
```

**`update(model: M, **fields) -> M`** — direct field update, bypasses dirty tracking. For targeted writes without a `get` round-trip.

```python
await repo.update(user, name='Bob', age=31)
# UPDATE user SET name = 'Bob', age = 31 WHERE id = user:alice
```

**`delete(model: M) -> None`**

```python
await repo.delete(user)
# DELETE user WHERE id = user:alice
```

---

## 7. Use Cases

### User with value objects and embedded address

```python
class Email(String):
    name = 'string'

    @classmethod
    def validate(cls, value: str) -> str:
        value = value.strip().lower()
        if '@' not in value:
            raise ValueError('invalid email')
        return value

    @property
    def domain(self) -> str:
        return self.split('@')[1]


class Address(EmbeddedModel):
    street: String
    city: String
    country: String


class User(Model):
    __table__ = 'user'
    name: String
    email: Email
    address: Option[Address]


repo = UserRepository(session)

user = User(name='Alice', email='alice@example.com', address=None)
user = await repo.save(user)

user.email.domain    # 'example.com'
user.address = Address(street='123 Main St', city='London', country='UK')
await repo.save(user)
# UPDATE user SET address = { street: "123 Main St", ... } WHERE id = ...
```

### Blog with record links and graph traversal

```python
class Post(Model):
    __table__ = 'post'
    title: String
    body: String
    author: RecordLink[User]


class Likes(Relation):
    __table__ = 'likes'
    in_: RecordLink[User] = Field(alias='in')
    out: RecordLink[Post]
    liked_at: Datetime


# Fetch with author inlined
result = await session.execute(
    Select(Post).from_(Post).fetch(Post.author)
)
post = result.first()
post.author.name    # 'Alice' — User instance, not RecordID

# Graph traversal
Select((User.name, User.likes.title)).from_(User)
# SELECT name, ->likes->post.title FROM user
```

### DDD aggregate with rich value objects

```python
class Money(Float):
    name = 'float'

    @classmethod
    def validate(cls, value: float) -> float:
        if value < 0:
            raise ValueError('Amount cannot be negative')
        return round(value, 2)

    def __add__(self, other: 'Money') -> 'Money':
        return Money(float(self) + float(other))

    def __str__(self) -> str:
        return f'${float(self):.2f}'


class Account(Model):
    __table__ = 'account'
    owner: RecordLink[User]
    balance: Money


account = await repo.get(account_id)
account.balance              # Money(100.0)
str(account.balance)         # '$100.00'
account.balance + Money(50)  # Money(150.0)
account.balance = Money(-5)  # raises ValueError immediately
```

### Typed collections and sets

```python
class Article(Model):
    __table__ = 'article'
    title: String
    tags: Set[String]                      # deduplicated, sorted
    related: Array[RecordLink['Article']]  # ordered list of links
    score: Option[Float]


article.tags.add('python')     # set methods work — Set IS a set
await repo.save(article)
# UPDATE article SET tags = {"python"} WHERE id = ...
```

### Record ID range select

```python
# Select temperature readings for London in a time range
Select(Temperature).from_(
    RecordID('temperature', Range(
        start=['London', Datetime(start)],
        end=['London', Datetime(end)],
        end_inclusive=True,
    ))
)
# SELECT * FROM temperature:['London', d'...']..=['London', d'...']
```

### Cast in queries

```python
from surorm import cast

Select((cast(String, User.age),)).from_(User)
# SELECT <string>age FROM user
```

---

## 8. Public API

```python
# Core
from surorm import Model, Relation, EmbeddedModel, Field, RecordLink, Repository, Session, cast

# Types
from surorm.data_model import (
    String, Int, Float, Decimal, Boolean,
    Datetime, Duration,
    Bytes,
    Array, Set, Option,
    Object,
    RecordID, UUID, File,
    Range,
    Null,
)

# Statement builders (unchanged — see design.md)
from surorm.statements import Select, Create, Update, Delete, Relate
from surorm.statements import DefineTable, DefineField, DefineIndex
```

### Session and Result

`Session` wraps the raw `AsyncWsSurrealConnection` from the SurrealDB Python SDK:

```python
from surorm import Session
from surrealdb import AsyncWsSurrealConnection

connection = AsyncWsSurrealConnection(...)
session = Session(connection)
```

**`session.execute(stmt: Statement) -> Result`** — runs any statement and returns a `Result`.

`Result` interface:

| Method | Returns | Description |
|---|---|---|
| `.all()` | `list[M]` | Deserializes all records to model instances |
| `.first()` | `M \| None` | First record or `None` |
| `.dicts()` | `list[dict]` | Raw SurrealDB response dicts |

`Select` tracks its target model; `Result` uses it to call `Model.model_validate()` automatically.

### Breaking changes from previous design

| Old | New |
|---|---|
| `Annotated[str, Field(String)]` | `name: String` |
| `Record(table, id_)` (value type) | `RecordID(table, id_)` |
| `Annotated[User, Record(User)]` | `RecordLink[User]` |
| `Manager` | `Repository[M]` |
| `Field(String)` | `Field()` — type read from annotation |
| `TypedObject` | removed |
