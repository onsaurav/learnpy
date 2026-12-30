# Day 48: Capstone: Pydantic Contracts and Async Repositories

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2 (schemas), Drill 1 |
| 2 | Level 3 and 4 (repositories), Drills 2 and 3 |

**Today you will:**
- Define the API contract: what comes in, what goes out, nothing more.
- Write async repositories behind `Protocol`s, so the service layer can be tested with fakes.
- Add filtering, sorting and pagination done in SQL, not in Python.

> Build day: try every step from memory first.

---

## Warm-up (5 min, from Days 01–47, answer before opening)
1. Which `model_config` setting lets Pydantic read attributes from an ORM object?
2. How do you get only the fields the client actually sent in a PATCH body?
3. Write a `select` with a `where`, an `order_by` and a `limit`.
4. When does a `Protocol` check happen: at run time or by the type checker?
5. What does `(await session.scalars(stmt)).all()` return?

<details><summary>Answers</summary>

1. `model_config = ConfigDict(from_attributes=True)`.
2. `payload.model_dump(exclude_unset=True)`.
3. `select(Task).where(Task.owner_id == uid).order_by(Task.due_date).limit(20)`.
4. By the type checker (mypy/Pylance), unless you add `@runtime_checkable` and use `isinstance`.
5. A list (a `Sequence`) of ORM objects.
</details>

---

## Level 1: Beginner: one schema per direction

### Why several schemas per entity
| Schema | Direction | Contains |
|---|---|---|
| `TaskCreate` | in (POST) | title, description, priority, due_date. **No** id, owner, status, timestamps |
| `TaskUpdate` | in (PATCH) | the same fields, **all optional** |
| `TaskOut` | out | everything safe to show, including id, status, timestamps |
| `TaskPage` | out | `items: list[TaskOut]`, `total`, `limit`, `offset` |

The client can't set `owner_id` or `id`: they're simply not in the input schemas. That's security by design.

### Step 1: Shared fields with a base class
```python
class TaskBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    priority: int = Field(default=3, ge=1, le=5)

class TaskCreate(TaskBase): ...
class TaskOut(TaskBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: TaskStatus
```

### Step 2: The PATCH schema
All fields optional, with `None` defaults: `title: str | None = Field(default=None, min_length=1, max_length=200)`.
Then in the repository/service: `changes = payload.model_dump(exclude_unset=True)` gives only what was sent.
✅ `TaskUpdate(priority=5).model_dump(exclude_unset=True)` → `{'priority': 5}`.

### Step 3: Webhook schemas
`WebhookCreate`: `url: HttpUrl`, `events: list[EventType]` (a `StrEnum`, at least one: `Field(min_length=1)`).
`WebhookOut` never shows the `secret`, except once in `WebhookCreated` right after creation.

---

## Level 2: Intermediate: validation that matches the rules

- `due_date` in the past on create → a `field_validator` raising `ValueError("due_date must not be in the past")`.
- Strip whitespace from titles: `model_config = ConfigDict(str_strip_whitespace=True)`.
- Query parameters as a model:
```python
class TaskFilters(BaseModel):
    status: TaskStatus | None = None
    sort: Literal["due_date", "-due_date", "priority", "-priority", "created_at"] = "created_at"
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)
```
In FastAPI: `filters: Annotated[TaskFilters, Query()]` reads them all from the query string.

> 🧠 `HttpUrl` is a Pydantic URL type, not a `str`. Convert with `str(payload.url)` before storing it in a `String` column.

---

## Level 3: Advanced: repositories behind Protocols

### Step 1: The Protocol (in `repositories.py` or a `ports.py`)
```python
class TaskRepo(Protocol):
    async def add(self, task: Task) -> Task: ...
    async def get_for_owner(self, task_id: int, owner_id: int) -> Task | None: ...
    async def list_for_owner(self, owner_id: int, filters: TaskFilters) -> tuple[list[Task], int]: ...
    async def delete(self, task: Task) -> None: ...
```
Services (Day 49) type their parameters with `TaskRepo`. The real class `SqlTaskRepo` and a test `InMemoryTaskRepo` both fit it.

### Step 2: The SQL implementation
- `get_for_owner` filters by **both** id and owner. Not found and "not yours" look the same: `None`.
- `list_for_owner` builds one statement, adds `.where(...)` only for filters that are set, then:
  - the **total** with `select(func.count()).select_from(stmt.subquery())`,
  - the page with `.order_by(...)`, `.limit()`, `.offset()`.
- Sorting from a string: map `"-due_date"` to `Task.due_date.desc()` with a small dict. Never put user text into SQL directly.

### Step 3: Commit where?
Choose one rule and write it in `ARCHITECTURE.md`:
- **Repositories `flush()`, the service (or a unit-of-work dependency) commits.** One request = one transaction. Recommended.
- Repositories commit themselves: simpler, but two repo calls can't be one transaction.

`await session.flush()` sends the SQL and fills `task.id`, without ending the transaction.

---

## Level 4: Expert: notes
- **Return ORM objects or schemas from repos?** Returning ORM objects keeps repos thin; returning schemas isolates layers more. Either is fine: be consistent.
- **Count queries cost.** For huge tables, cursor pagination (`WHERE id > last_id LIMIT n`) avoids `COUNT(*)` and `OFFSET` scanning.
- **Generic repositories** (`Repo[T]`) save lines but hide queries. Explicit methods per need are easier to read and optimise.
- **N+1 again:** if `TaskOut` shows something related, load it with `selectinload` in the repo (Day 39).
- **Validation layers:** Pydantic checks shape, the service checks rules, the database checks integrity. Each catches different bugs.

---

## Pitfalls
- **One schema for input and output** → clients can send `id` or `owner_id`.
- **`model_dump()` without `exclude_unset`** in PATCH → fields not sent are overwritten with `None`.
- **Filtering and paginating in Python** after loading all rows → slow, and wrong totals.
- **Building `order_by` from raw strings** → errors or injection risks. Map allowed values.
- **Forgetting the owner filter** in one query → users see each other's data.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Schemas | `Create` / `Update` (all optional) / `Out` (`from_attributes=True`) / `Page` |
| PATCH | `payload.model_dump(exclude_unset=True)` |
| Query model | `filters: Annotated[TaskFilters, Query()]` |
| Count | `select(func.count()).select_from(stmt.subquery())` |
| Page | `.order_by(col.desc()).limit(n).offset(k)` |
| Protocol | `class TaskRepo(Protocol): async def get(...) -> Task | None: ...` |
| Transaction | repos `flush()`, service commits |

---

## REPL explorations
1. `TaskUpdate().model_dump(exclude_unset=True)` vs `model_dump()`?
2. `TaskOut.model_json_schema()["required"]`: which fields?
3. `print(select(Task).order_by(Task.due_date.desc().nulls_last()))`: what SQL?
4. Does `isinstance(SqlTaskRepo(session), TaskRepo)` work without `@runtime_checkable`?
5. `TaskFilters(limit=0)`: what error?

<details><summary>Answers</summary>

1. `{}` vs a dict with every field set to `None` (or its default).
2. Every field without a default.
3. `ORDER BY tasks.due_date DESC NULLS LAST`.
4. No: `TypeError: Instance and class checks can only be used with @runtime_checkable protocols`.
5. `Input should be greater than or equal to 1`.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/capstone/`.

### Drill 1: Beginner: `schemas.py`
- User: `UserCreate`, `UserOut`, `Token`. Task: `TaskCreate`, `TaskUpdate`, `TaskOut`, `TaskPage`, `TaskFilters`.
  Webhook: `WebhookCreate`, `WebhookOut`, `WebhookCreated`, `DeliveryOut`.
- A small test file `tests/unit/test_schemas.py`: 6+ tests for validation rules (priority range, past due date, empty events, stripped title).

<details><summary>Hint 1</summary>`date.today()` in the validator. Think: which time zone is "today"? Write the decision down.</details>
<details><summary>Hint 2</summary>`pytest.raises(ValidationError)` + check `exc_info.value.errors()[0]["loc"]`.</details>
<details><summary>Hint 3</summary>`WebhookCreated(WebhookOut)` adds just `secret: str`.</details>

### Drill 2: Intermediate: `repositories.py`
- Protocols `UserRepo`, `TaskRepo`, `WebhookRepo`, `DeliveryRepo`, and their SQL implementations.
- `list_for_owner` with status filter, the 5 sort options, limit/offset, and the total.
- Repos only `flush()`. No `commit()` in this file.

<details><summary>Hint 1</summary>`SORTS: dict[str, ColumnElement[Any]] = {"due_date": Task.due_date.asc(), ...}`.</details>
<details><summary>Hint 2</summary>Build `base = select(Task).where(Task.owner_id == owner_id)`, then `if filters.status: base = base.where(...)`.</details>
<details><summary>Hint 3</summary>`WebhookRepo.active_for_event(owner_id, event)`: in SQLite, filtering inside a JSON list is awkward. Load the owner's active webhooks and filter in Python; note it as a known limit.</details>

### Drill 3: Advanced: repository tests + in-memory fakes
- `tests/integration/test_repositories.py` against in-memory SQLite: owner isolation, every sort, pagination edges (offset past the end → empty items, correct total).
- `tests/fakes.py` with `InMemoryTaskRepo` etc. that **pass mypy as the Protocols** (assign one to a variable typed as the Protocol).

<details><summary>Hint 1</summary>`repo: TaskRepo = InMemoryTaskRepo()` makes mypy check the fake fits.</details>
<details><summary>Hint 2</summary>The fake can keep a `dict[int, Task]` and an `itertools.count(1)` for ids.</details>
<details><summary>Hint 3</summary>`ORM` objects can be created without a session (`Task(title=...)`) for fakes.</details>

### Expert stretch goals (optional)
1. Add cursor pagination as a second option (`?after_id=`), and compare query plans with `EXPLAIN QUERY PLAN`.
2. A unit-of-work class (`async with uow:` commits or rolls back) used by services.
3. Full-text-ish search on title with `ilike`, plus an index, and measure with 10 000 tasks.

---

## Self-check (tick honestly before saying "done")
- [ ] I can explain why each entity has several schemas.
- [ ] I can write a PATCH flow with `exclude_unset` **without looking at this page**.
- [ ] My repositories filter by owner in every query.
- [ ] Filtering, sorting, paging and counting happen in SQL.
- [ ] My fakes satisfy the Protocols under mypy.
- [ ] Drill 1 done. (Drills 2–3 are a bonus, but Drill 2 is needed for Day 49.)

**Next:** [Day 49: Capstone: domain services and unit tests](day-49-capstone-services.md)
