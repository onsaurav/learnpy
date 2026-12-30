# Day 23: Runtime Validation & Serialization with Pydantic v2

**Time:** 3 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up and Level 1 |
| 2 | Level 2 and Drill 1 |
| 3 | Level 3, then Drill 2 if time allows |

**Today you will:**
- Check data from outside (JSON, users, files) **while the program runs**.
- Convert text like `"36"` into the right types automatically, and get clear errors when it can't.
- Turn models back into dicts and JSON.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Setup (once)
```powershell
uv add pydantic
```
✅ `pyproject.toml` now lists `pydantic` under `dependencies`.

---

## Warm-up (5 min, from Days 01–22, answer before opening)
1. Does a `@dataclass` with `age: int` reject `age="old"`?
2. What does `json.loads` return, type-wise?
3. What does `__post_init__` let you do?
4. In a `match`, how do you check that a value is a `str` and capture it?
5. What does `raise ... from error` keep?

<details><summary>Answers</summary>

1. No. Type hints aren't checked at runtime.
2. `Any`: whatever the JSON held (dict, list, str…). Unchecked.
3. Check or compute fields right after the generated `__init__`.
4. `case str(name):`
5. The original error, as the cause.
</details>

---

## Level 1: Beginner: your first model

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Validation** | Checking that data is correct. |
| **Coercion / parsing** | Converting data to the right type: `"36"` → `36`. |
| **Model** | A class that inherits from `BaseModel`. It describes and checks one shape of data. |
| **Serialization** | Turning an object into dicts or JSON text, to store or send it. |
| **Boundary** | The place where data enters your program: an API request, a file, user input. |

### Step 1: Define and create
```python
from pydantic import BaseModel

class User(BaseModel):
    name: str
    age: int
    email: str | None = None
```
| Type this | You should see |
|---|---|
| `User(name="Ada", age=36)` | `User(name='Ada', age=36, email=None)` |
| `User(name="Ada", age="36")` | `age=36`: the text was **converted** to an int |
| `User(name="Ada")` | `ValidationError: 1 validation error for User` / `age` / `Field required` |
| `User(name="Ada", age="old")` | `Input should be a valid integer, unable to parse string as an integer` |

It looks like a dataclass, but **it checks and converts at runtime**.

### Step 2: Read a validation error
```
2 validation errors for User
name
  String should have at least 2 characters [type=string_too_short, input_value='A', input_type=str]
age
  Input should be greater than 0 [type=greater_than, input_value=-1, input_type=int]
```
Read it as: **which field** → **what's wrong** → **[error type, the value you gave]**.
Pydantic reports **all** errors at once, not just the first.

### Step 3: Catch it
```python
from pydantic import ValidationError

try:
    User(name="Ada", age="old")
except ValidationError as error:
    print(error.error_count())       # 1
    print(error.errors()[0]["loc"])  # ('age',)
    print(error.errors()[0]["msg"])  # Input should be a valid integer, ...
```
`errors()` gives a list of dicts, so you can build your own messages.

### Step 4: From and to JSON
| Type this | You should see |
|---|---|
| `u = User.model_validate_json('{"name": "Bob", "age": 5}')` | a `User` |
| `u.model_dump()` | `{'name': 'Bob', 'age': 5, 'email': None}` |
| `u.model_dump_json()` | `'{"name":"Bob","age":5,"email":null}'` |
| `User.model_validate({"name": "Bob", "age": 5})` | a `User`, from a dict |

> 🧠 `model_validate_json` parses **and** validates in one fast step. Prefer it over `json.loads` + `User(**data)`.

---

## Level 2: Intermediate: constraints and nesting

### `Field` constraints
```python
from pydantic import BaseModel, Field

class Product(BaseModel):
    sku: str = Field(min_length=3, max_length=12, pattern=r"^[A-Z0-9-]+$")
    price: float = Field(gt=0)
    quantity: int = Field(default=1, ge=1, le=99)
    tags: list[str] = Field(default_factory=list)
```
| Constraint | Means |
|---|---|
| `gt`, `ge`, `lt`, `le` | greater than, ≥, less than, ≤ |
| `min_length`, `max_length` | for strings and lists |
| `pattern` | a regex (Day 10) the string must match |
| `default`, `default_factory` | like dataclasses (Day 18) |

`tags: list[str] = []` is actually fine in Pydantic (it copies defaults), but `default_factory` is the clear habit.

### Nested models
```python
class Address(BaseModel):
    city: str
    zip_code: str

class Customer(BaseModel):
    name: str
    address: Address
    orders: list[Product] = []
```
`Customer.model_validate({"name": "Ada", "address": {"city": "London", "zip_code": "N1"}})` builds the nested `Address`
automatically. An error inside shows the full path, e.g. `address.zip_code` or `orders.0.price`.

### Useful ready-made types
| Type | Checks |
|---|---|
| `datetime`, `date` | ISO text like `"2026-12-30"` is converted (Day 10) |
| `Literal["basic", "pro"]` | exactly one of these values (Day 22) |
| `StrEnum` members | text converted into the enum (Day 22) |
| `HttpUrl` | a valid http(s) URL |
| `EmailStr` | an e-mail address (needs `uv add "pydantic[email]"`) |
| `PositiveInt`, `NonNegativeFloat` | shortcuts for common constraints |

### Model options with `model_config`
```python
from pydantic import ConfigDict

class StrictUser(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    name: str
    age: int
```
| Option | Effect |
|---|---|
| `strict=True` | No conversion: `"36"` for an `int` is an error |
| `extra="forbid"` | Unknown keys are errors (default: silently ignored) |
| `frozen=True` | Can't change fields after creation; hashable |
| `str_strip_whitespace=True` | Strips spaces from all strings |

---

## Level 3: Advanced: custom validators and serialization

### `@field_validator`: check or clean one field
```python
from pydantic import field_validator

class Signup(BaseModel):
    username: str

    @field_validator("username")
    @classmethod
    def clean_username(cls, value: str) -> str:
        value = value.strip().lower()
        if not value.isalnum():
            raise ValueError("only letters and digits")
        return value
```
- It runs **after** the type is checked (the default "after" mode). You receive a real `str`.
- **Return** the value: the returned value is what gets stored. You can clean it here.
- `raise ValueError(...)` becomes a normal validation error for that field.

### `@model_validator`: rules across several fields
```python
from pydantic import model_validator
from typing import Self

class Booking(BaseModel):
    start: date
    end: date

    @model_validator(mode="after")
    def check_dates(self) -> Self:
        if self.end <= self.start:
            raise ValueError("end must be after start")
        return self
```
Use it when one field depends on another.

### Computed fields
```python
from pydantic import computed_field

class Line(BaseModel):
    price: float
    quantity: int

    @computed_field
    @property
    def total(self) -> float:
        return self.price * self.quantity
```
`total` appears in `model_dump()` and the JSON output, but isn't an input.

### Controlling the output
| Call | Gives |
|---|---|
| `m.model_dump(exclude={"password"})` | everything except that field |
| `m.model_dump(include={"name"})` | only that field |
| `m.model_dump(exclude_none=True)` | drops `None` values |
| `m.model_dump(mode="json")` | only JSON-safe types (dates become strings) |
| `m.model_dump(by_alias=True)` | uses aliases as keys |
| `m.model_copy(update={"age": 37})` | a changed copy |

### Aliases: different names outside and inside
```python
class Event(BaseModel):
    event_type: str = Field(alias="eventType")
```
The JSON key is `eventType`, your Python attribute is `event_type`. Add `model_config = ConfigDict(populate_by_name=True)`
to also accept the Python name.

---

## Level 4: Expert: professional notes
- **Validate at the boundary, trust inside.** Parse outside data into models as soon as it arrives. Inside the program,
  pass the models around and don't re-check. Dataclasses (Day 18) are fine for purely internal data.
- **`TypeAdapter`** validates types that aren't models: `TypeAdapter(list[int]).validate_json("[1, 2]")`.
- **Discriminated unions:** `Field(discriminator="type")` on a union of models picks the right model by a field's value,
  fast and with clear errors. Perfect for event payloads (compare your Day 22 dispatcher).
- **`mode="before"` validators** see the raw input before type conversion. Use them to accept odd formats (e.g. `"1,5"` → `1.5`).
- **Pydantic's core is written in Rust** (pydantic-core), so it's fast. Still, validating the same trusted data repeatedly wastes time.
- **`model_construct()`** builds a model **without** validation. Only for data you already trust.
- **`model_json_schema()`** produces a JSON Schema. FastAPI (Day 35) uses this to generate API docs.
- **Settings** from environment variables use `pydantic-settings` (Day 26).

---

## Pitfalls
- **Forgetting `@classmethod`** under `@field_validator` → errors about the signature. Order: `@field_validator` on top, then `@classmethod`.
- **Forgetting to `return`** in a validator stores `None`.
- **Expecting extra keys to fail.** By default they're **ignored**. Use `extra="forbid"` when typos should be errors.
- **`int` accepts `"36"` and `36.0`** but not `36.5`. In lax mode, conversion is helpful but surprising. Use `strict=True` where needed.
- **Mixing up v1 and v2 names:** `.dict()`, `.json()`, `parse_obj`, `@validator` are **v1**. Use `model_dump`, `model_dump_json`,
  `model_validate`, `@field_validator`.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Model | `class User(BaseModel): name: str; age: int = Field(gt=0)` |
| In | `User(...)` · `User.model_validate(dict)` · `User.model_validate_json(text)` |
| Out | `.model_dump()` · `.model_dump(mode="json")` · `.model_dump_json()` · `.model_copy(update={...})` |
| Errors | `except ValidationError as e:` · `e.errors()` · `e.error_count()` |
| Constraints | `gt ge lt le min_length max_length pattern default_factory` |
| One field | `@field_validator("x")` + `@classmethod` → return the value |
| Several fields | `@model_validator(mode="after")` → return `self` |
| Config | `model_config = ConfigDict(strict=True, extra="forbid", frozen=True)` |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. What does `User(name="Ada", age=36.0)` give? And `age=36.5`?
2. What does `User.model_fields` show?
3. What does `User.model_json_schema()` look like?
4. With a `date` field, what does `model_dump()` give vs `model_dump(mode="json")`?
5. What does `User(name="Ada", age=36, nickname="A")` do by default?

<details><summary>Answers</summary>

1. `age=36` for `36.0`. `36.5` is an error: "Input should be a valid integer, got a number with a fractional part".
2. A dict of field names to `FieldInfo` objects: type, default, constraints.
3. A dict in JSON Schema format, with `properties`, `required` and `type`s.
4. A `date` object vs the text `'2026-12-30'`.
5. Ignores `nickname` silently.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/day23/`. All the logic is yours.

### Drill 1: Beginner: `practice/day23/user_model.py`
**Goal:** validate sign-up data and print friendly errors.

`SignupForm` with: `username` (3–20 characters), `age` (13–120), `plan` (`Literal["free", "pro"]`, default `"free"`),
`newsletter` (bool, default `False`).

Validate these 4 dicts and print exactly:
```
OK: username='ada99' age=36 plan='pro' newsletter=True
OK: username='bob' age=20 plan='free' newsletter=False
FAILED: username: String should have at least 3 characters
FAILED: age: Input should be less than or equal to 120; plan: Input should be 'free' or 'pro'
```
Inputs: `{"username": "ada99", "age": "36", "plan": "pro", "newsletter": "yes"}`, `{"username": "bob", "age": 20}`,
`{"username": "x", "age": 30}`, `{"username": "carol", "age": 200, "plan": "gold"}`.

<details><summary>Hint 1</summary>`Field(min_length=3, max_length=20)` and `Field(ge=13, le=120)`.</details>
<details><summary>Hint 2</summary>`"yes"` becomes `True` for a `bool` field in lax mode. Try it in the REPL.</details>
<details><summary>Hint 3</summary>Build each FAILED part from `error["loc"][0]` and `error["msg"]`, then `"; ".join(...)`.</details>

### Drill 2: Intermediate: `practice/day23/webhook.py`
**Goal:** parse a nested webhook payload from raw JSON text.

Model this payload (type it as a JSON string in your file):
```json
{"id": "evt_1", "created": "2026-12-30T10:00:00Z", "type": "order.paid",
 "data": {"order_id": 42, "customer": {"email": "ADA@Example.com ", "name": "Ada"},
          "items": [{"sku": "PEN-1", "qty": 2, "price": 1.5}, {"sku": "BOOK-7", "qty": 1, "price": 12.99}]}}
```
1. Models: `Item`, `Customer`, `OrderData`, `WebhookEvent`. `type` is a `StrEnum` with `order.paid` and `order.refunded`.
2. A field validator cleans the e-mail: strip and lower-case.
3. A model validator on `OrderData`: at least one item.
4. A computed field `total` on `OrderData`.
5. Parse with `model_validate_json`. Print the event id, customer e-mail, number of items and the total.
   Then break the JSON in 3 different ways and print each error's location path, like `data.items.0.qty`.

<details><summary>Hint 1</summary>`created: datetime` parses the `Z` time automatically.</details>
<details><summary>Hint 2</summary>`".".join(str(part) for part in error["loc"])` builds the path.</details>
<details><summary>Hint 3</summary>`Field(min_length=1)` on the list is simpler than a model validator. Do it once each way.</details>

### Drill 3: Advanced: `practice/day23/config_io.py`
**Goal:** a settings file that round-trips safely.

1. `AppConfig` (frozen, `extra="forbid"`) with `name`, `debug: bool`, `port: int` (1024–65535), `admins: list[str]`,
   `started: date`, and `db: DbConfig` (`url`, `pool_size` 1–20).
2. `save(config, path)` writes JSON with `model_dump_json(indent=2)`. `load(path)` reads it back.
3. Show: load → change the port with `model_copy` → save → load again → equal to the changed config.
4. A misspelt key (`"prot": 8000`) in the file must produce a clear error, not be ignored.

<details><summary>Hint 1</summary>`Path.read_text` / `write_text` from Day 09.</details>
<details><summary>Hint 2</summary>`model_copy(update=...)` does **not** validate the update. What's a safer way to get a valid changed copy?</details>
<details><summary>Hint 3</summary>Validate `{**old.model_dump(), "port": 9000}` with `model_validate`.</details>

### Expert stretch goals (optional)
1. Use a discriminated union for the webhook: `OrderPaid | OrderRefunded` with `Field(discriminator="type")`.
2. Write a `mode="before"` validator that accepts prices like `"1,50"`.
3. Generate the JSON Schema of `WebhookEvent` and save it to a file.

---

## Self-check (tick honestly before saying "done")
- [ ] I can write a model with constraints and parse JSON into it **without looking at this page**.
- [ ] I can read a `ValidationError` and print my own messages from `errors()`.
- [ ] I can write a field validator and a model validator.
- [ ] I can dump a model to a dict and JSON, including and excluding fields.
- [ ] I can explain when to use Pydantic and when a dataclass.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 24: Testing with pytest](day-24-pytest-basics.md)
