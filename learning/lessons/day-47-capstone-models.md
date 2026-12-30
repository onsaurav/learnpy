# Day 47: Capstone: Models and the First Migration

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2, Drill 1 |
| 2 | Level 3 and 4, Drills 2 and 3 |

**Today you will:**
- Turn the entities from `ARCHITECTURE.md` into SQLAlchemy models, from memory.
- Use enums, constraints and timestamps the database itself enforces.
- Create the first Alembic migration and check it with a quick test.

> Capstone days are **build days**: little new theory, lots of recall. Try each step from memory first; open old lessons only when stuck.

---

## Warm-up (5 min, from Days 01–46, answer before opening)
1. Write the `Mapped` annotation for an optional text column.
2. How do you declare a one-to-many relationship on both sides?
3. What does `ondelete="CASCADE"` on a foreign key do, and how does it differ from `cascade="all, delete-orphan"` on a relationship?
4. Which env.py setting makes SQLite migrations work for column changes?
5. What does `StrEnum` give you over a plain `Enum`?

<details><summary>Answers</summary>

1. `Mapped[str | None] = mapped_column(Text)` (or `String(n)`).
2. `relationship(back_populates="...")` on both, with a `ForeignKey` column on the "many" side, and `Mapped[list[Child]]` on the parent.
3. `ondelete` is enforced by the **database**. `cascade=` is done by the **ORM** in Python when you delete through a session. You often want both.
4. `render_as_batch=True`.
5. Members are real strings: `TaskStatus.DONE == "done"` is `True`, and they serialise to JSON naturally.
</details>

---

## Level 1: Beginner: the models

### Step 1: A shared `Base` with timestamps
```python
class Base(DeclarativeBase):
    pass

class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
```
A **mixin** is a small class that adds fields to any model that inherits from it: `class Task(TimestampMixin, Base)`.

### Step 2: Enums as columns
```python
class TaskStatus(StrEnum):
    TODO = "todo"
    DOING = "doing"
    DONE = "done"

status: Mapped[TaskStatus] = mapped_column(default=TaskStatus.TODO)
```
SQLAlchemy stores the enum by its **name** by default (`"TODO"`). To store the value (`"todo"`), use
`mapped_column(Enum(TaskStatus, values_callable=lambda e: [m.value for m in e]))`. Pick one and stay consistent.

### Step 3: Write the four models
`User`, `Task`, `Webhook`, `Delivery`, exactly as in your `ARCHITECTURE.md`. Use `__tablename__` in the plural (`tasks`).

✅ `uv run python -c "from taskhook.models import Base; print(sorted(Base.metadata.tables))"` prints your 4 table names.

---

## Level 2: Intermediate: constraints and the right types

### Let the database protect the data
| Rule | How |
|---|---|
| email unique | `mapped_column(String(320), unique=True, index=True)` |
| priority 1–5 | `__table_args__ = (CheckConstraint("priority BETWEEN 1 AND 5", name="ck_task_priority"),)` |
| fast "my tasks" queries | `Index("ix_tasks_owner_status", "owner_id", "status")` in `__table_args__` |
| delete user → delete their tasks | `ForeignKey("users.id", ondelete="CASCADE")` + `relationship(cascade="all, delete-orphan")` |
| updated time | `mapped_column(server_default=func.now(), onupdate=func.now())` |

### Storing lists and dicts
`Webhook.events` (a list of event names) and `Delivery.payload` (a dict): use `mapped_column(JSON)`.
`Mapped[list[str]]` + `JSON` works in SQLite and PostgreSQL.

> 🧠 ORM objects don't notice when you change a list **inside** a JSON column (`webhook.events.append(...)`). Assign a new list instead: `webhook.events = [*webhook.events, "x"]`.

### Naming constraints
Alembic needs names for constraints to drop or change them later. Give `MetaData` a naming convention once:
```python
class Base(DeclarativeBase):
    metadata = MetaData(naming_convention={"ix": "ix_%(column_0_label)s", "uq": "uq_%(table_name)s_%(column_0_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s", "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s", "pk": "pk_%(table_name)s"})
```

---

## Level 3: Advanced: the first migration

1. `uv run alembic init migrations` in `practice/capstone`.
2. In `env.py`: `target_metadata = Base.metadata`, `render_as_batch=True`, the URL from your settings (the **sync** form).
3. `uv run alembic revision --autogenerate -m "initial schema"`. **Read it**: 4 tables, the indexes, the check constraint, the foreign keys with `ondelete`.
4. `uv run alembic upgrade head`, then `downgrade base`, then `upgrade head` again. All three must work.

### SQLite and foreign keys
SQLite **ignores** foreign keys unless each connection turns them on. Add an event listener in `db.py`:
```python
@event.listens_for(engine.sync_engine, "connect")
def _fk_on(dbapi_conn, _record) -> None:
    dbapi_conn.execute("PRAGMA foreign_keys=ON")
```
Without it, `ondelete="CASCADE"` does nothing in SQLite.

---

## Level 4: Expert: notes
- **Model the rules you can.** Unique, not null, check constraints and foreign keys catch bugs even when someone bypasses your service layer.
- **`server_default` vs `default`:** server defaults also apply to rows inserted by migrations or raw SQL.
- **Timezones:** store UTC. `DateTime(timezone=True)` on PostgreSQL; SQLite has no timezone type, so be consistent in Python.
- **Don't expose ORM models** in the API. Schemas (Day 48) are the contract; models can change freely behind them.
- **A smoke test for migrations** in CI (upgrade from empty, then downgrade) catches broken migrations early.

---

## Pitfalls
- **Enum stored by name while you compare with values** in raw SQL → no matches.
- **SQLite without `PRAGMA foreign_keys=ON`** → cascades silently don't happen.
- **Mutating a JSON list in place** → change not saved.
- **Unnamed constraints** → later migrations can't drop them.
- **Importing `Base` from one module and models never imported** in `env.py` → empty migration.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Mixin | `class TimestampMixin: created_at: Mapped[datetime] = mapped_column(server_default=func.now())` |
| Enum | `Mapped[TaskStatus]` · values: `Enum(..., values_callable=...)` |
| Rules | `unique=True` · `CheckConstraint(...)` · `Index(...)` · `ondelete="CASCADE"` |
| JSON | `Mapped[list[str]] = mapped_column(JSON)` · reassign, don't mutate |
| SQLite FKs | `PRAGMA foreign_keys=ON` on connect |
| Migrate | `revision --autogenerate` → read → `upgrade head` → `downgrade base` → `upgrade head` |

---

## REPL explorations (use `uv run python`, `echo=True`)
1. `from sqlalchemy.schema import CreateTable; print(CreateTable(Task.__table__))`: what SQL do you see?
2. Store a task with status `TaskStatus.DONE` and read the raw column with `sqlite3`. Name or value?
3. Insert a task with priority 9 through the ORM. What exception?
4. Delete a user with tasks, with and without the foreign-key PRAGMA. How many tasks remain?
5. `Task.__table__.indexes`: what's in it?

<details><summary>Answers</summary>

1. The full `CREATE TABLE tasks (...)` with types, constraints and foreign keys.
2. `DONE` by default (the name), unless you used `values_callable`.
3. `sqlalchemy.exc.IntegrityError` (`CHECK constraint failed`).
4. Without the PRAGMA, the ORM cascade still deletes them **if** you delete through the session with the relationship loaded; a raw `DELETE` leaves orphans. With it, the database removes them too.
5. A set of `Index` objects, including your composite one.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/capstone/`.

### Drill 1: Beginner: four models
**File:** `src/taskhook/models.py`.
- `User`, `Task`, `Webhook`, `Delivery` with all fields from `ARCHITECTURE.md`, enums for task status and delivery status, relationships on both sides.
- The table-name check from Level 1 prints 4 tables.

<details><summary>Hint 1</summary>`Mapped[date | None]` for an optional due date.</details>
<details><summary>Hint 2</summary>Use `TYPE_CHECKING` or string names for forward references between models.</details>
<details><summary>Hint 3</summary>`Delivery` belongs to a `Webhook`; the user is reached through the webhook.</details>

### Drill 2: Intermediate: constraints, `db.py` and the migration
**Files:** `src/taskhook/db.py`, `migrations/`.
- Naming convention, unique email, the priority check, a composite index, cascades.
- `db.py`: async engine from settings, `async_sessionmaker`, `get_session`, the foreign-key PRAGMA listener.
- The initial migration: upgrade, downgrade, upgrade all work.

<details><summary>Hint 1</summary>Settings can hold `database_url` (async) and a computed `sync_database_url` for Alembic (replace `+aiosqlite`).</details>
<details><summary>Hint 2</summary>`@computed_field` or a plain `@property` on the settings class.</details>
<details><summary>Hint 3</summary>If autogenerate misses the check constraint, check that it's in `__table_args__` as a **tuple** (note the trailing comma).</details>

### Drill 3: Advanced: model tests
**File:** `tests/unit/test_models.py`.
- Using an in-memory async engine: unique email → `IntegrityError`; priority 0 and 6 rejected; deleting a user deletes their tasks and webhooks; `updated_at` changes on update.
- A test that runs `alembic upgrade head` and `downgrade base` on a temporary SQLite file (Alembic's `command` API).

<details><summary>Hint 1</summary>`from alembic import command; from alembic.config import Config`.</details>
<details><summary>Hint 2</summary>`cfg = Config("alembic.ini"); cfg.set_main_option("sqlalchemy.url", f"sqlite:///{tmp_path / 't.db'}")`.</details>
<details><summary>Hint 3</summary>For `updated_at`, SQLite's `now()` has one-second precision. Compare "not earlier than", or set the time yourself.</details>

### Expert stretch goals (optional)
1. Switch IDs to UUIDs (`Mapped[uuid.UUID]`, `default=uuid.uuid4`) and note the trade-offs in an ADR.
2. Add a `TaskEvent` audit table filled by the service on Day 49.
3. Run the migration against PostgreSQL in Docker (Day 45 compose) and fix any difference.

---

## Self-check (tick honestly before saying "done")
- [ ] I wrote all four models **from memory**, checking old lessons only for details.
- [ ] I know which rules the database enforces and how.
- [ ] The initial migration upgrades and downgrades cleanly.
- [ ] SQLite foreign keys are on, and I tested a cascade.
- [ ] `pytest`, `ruff`, `mypy` are green.
- [ ] Drill 1 done. (Drills 2–3 are a bonus, but Drill 2 is needed for Day 48.)

**Next:** [Day 48: Capstone: schemas and async repositories](day-48-capstone-repositories.md)
