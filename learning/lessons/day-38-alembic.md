# Day 38: Schema Migrations with Alembic

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2, Drill 1 |
| 2 | Level 3, Drill 2, then Drill 3 if time allows |

**Today you will:**
- Put your database structure under version control, like your code.
- Generate migrations automatically from your models.
- Upgrade and roll back the database safely.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Setup (once)
```powershell
uv add alembic
```

---

## Warm-up (5 min, from Days 01–37, answer before opening)
1. What does `Base.metadata.create_all(engine)` do with a table that already exists?
2. How do you make a column nullable in SQLAlchemy 2.0?
3. What does `index=True` on a column do?
4. What does a `git commit` record?
5. Where should a database URL come from in a real app (Day 26)?

<details><summary>Answers</summary>

1. Nothing: it skips existing tables and never changes them.
2. `Mapped[str | None]`.
3. Creates an index, which makes filtering and sorting on that column fast.
4. A snapshot of changes, with a message, that you can go back to.
5. Settings / environment variables.
</details>

---

## Level 1: Beginner: why migrations

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Schema** | The structure of a database: tables, columns, types, indexes. |
| **Migration** | A small script that changes the schema from one version to the next (`upgrade`), and back (`downgrade`). |
| **Revision** | One migration, with a unique id. They form a chain: each points to the one before. |
| **Head** | The newest revision. |
| **Autogenerate** | Alembic compares your models with the real database and writes the migration for you. |

### The problem
On Day 37 you added a model and called `create_all`. Now you add a column `Document.summary`. `create_all` sees the table
exists and does **nothing**. The code expects the column, the database doesn't have it → errors.
Deleting the database works on your laptop, but never in production, where the data matters.

### The idea
```
models.py changes   →   alembic revision --autogenerate   →   migrations/versions/xxxx_add_summary.py
                                                                     upgrade():   add column
                                                                     downgrade(): drop column
alembic upgrade head   →   the database now matches the models, data kept
```

### Step 1: Initialise (in `practice/docs_api`)
```powershell
cd practice/docs_api
uv run alembic init migrations
```
✅ New files:
```
alembic.ini                 ← settings (where the DB is, logging)
migrations/
    env.py                  ← connects Alembic to your models and database
    script.py.mako          ← the template for new migration files
    versions/               ← your migrations will live here
```

### Step 2: Connect Alembic to your models
In `migrations/env.py`, find `target_metadata = None` and change it:
```python
from app.models import Base
target_metadata = Base.metadata
```
In `alembic.ini`, set the database URL (later you'll read it from settings, Level 3):
```ini
sqlalchemy.url = sqlite:///docs.db
```

### Step 3: Start from an empty database
Delete the old `docs.db` from Day 37 (it was made by `create_all`), and **remove** `create_all` from the app's lifespan.
From now on, only Alembic changes the schema.

---

## Level 2: Intermediate: the daily commands

### Step 1: Generate the first migration
```powershell
uv run alembic revision --autogenerate -m "create workspaces and documents"
```
✅ `Generating ...\migrations\versions\1a2b3c4d5e6f_create_workspaces_and_documents.py ... done`

Open it. You'll see:
```python
revision = "1a2b3c4d5e6f"
down_revision = None            # the first one

def upgrade() -> None:
    op.create_table("workspaces", sa.Column("id", sa.Integer(), nullable=False), ...)
    op.create_table("documents", ...)
    op.create_index(op.f("ix_documents_owner"), "documents", ["owner"], unique=False)

def downgrade() -> None:
    op.drop_index(...)
    op.drop_table("documents")
    op.drop_table("workspaces")
```
> 🧠 **Always read a generated migration before running it.** Autogenerate is a helper, not an oracle.

### Step 2: Apply it
```powershell
uv run alembic upgrade head
```
✅ `Running upgrade  -> 1a2b3c4d5e6f, create workspaces and documents`. `docs.db` now has your tables, plus a small
`alembic_version` table that remembers which revision the database is at.

### The commands you'll use
| Command | Does |
|---|---|
| `alembic revision --autogenerate -m "msg"` | write a new migration from model changes |
| `alembic upgrade head` | apply all pending migrations |
| `alembic downgrade -1` | undo the last one |
| `alembic current` | which revision the database is at |
| `alembic history` | the list of revisions |
| `alembic check` | fails if the models have changes without a migration (great in CI) |
| `alembic revision -m "msg"` | an **empty** migration to fill by hand (data changes) |

### Step 3: Change a model, migrate again
Add to `Document`:
```python
summary: Mapped[str | None] = mapped_column(String(300))
word_count: Mapped[int] = mapped_column(default=0, server_default="0", index=True)
```
```powershell
uv run alembic revision --autogenerate -m "add summary and word count"
uv run alembic upgrade head
```
`server_default="0"` matters: existing rows need a value for the new non-nullable column. `default=0` only applies to
**new** rows created by Python.

---

## Level 3: Advanced: real-world details

### SQLite and `ALTER TABLE`
SQLite can't change or drop most columns in place. Alembic's **batch mode** works around it (copy table, change, rename).
In `migrations/env.py`, in **both** `context.configure(...)` calls, add:
```python
render_as_batch=True,
```
Then autogenerated migrations use `with op.batch_alter_table("documents") as batch_op:`, which works on SQLite and other databases.

### Read the URL from settings, not `alembic.ini`
In `env.py`:
```python
from app.settings import get_settings
config.set_main_option("sqlalchemy.url", get_settings().database_url)
```
Now the app and Alembic always use the same database, and tests/production can change it with an environment variable.

### Data migrations
Autogenerate only sees **structure**. Filling `word_count` for existing documents needs a hand-written step:
```python
def upgrade() -> None:
    op.execute("UPDATE documents SET word_count = length(body) - length(replace(body, ' ', '')) + 1 WHERE body != ''")
```
Keep data migrations simple and in plain SQL. Don't import your app's models there: models change, old migrations must not.

### What autogenerate misses
- Renaming a column or table (it sees "drop + add" → **data loss**). Edit the migration to use `op.alter_column(..., new_column_name=...)`.
- Some type changes and server defaults, depending on the database.
- Check constraints, and anything not in your models.

---

## Level 4: Expert: professional notes
- **Migrations are code:** commit them, review them, never edit one that's already been applied somewhere else. Add a new one instead.
- **One migration per logical change**, with a clear message. The history is documentation.
- **Downgrades** are for development. In production, people usually fix forward with a new migration.
- **Zero-downtime changes** take several steps: add a nullable column → deploy code that writes it → backfill → make it non-nullable.
- **Branches:** two developers creating migrations from the same head create two heads. `alembic merge heads` joins them.
- **`alembic stamp head`** marks a database as up to date without running anything. Useful for databases created another way.
- **Run migrations at deploy time** (Day 45: in the container start command), not from inside the app's startup code with many workers at once.
- **`alembic check` in CI** stops "forgot to generate the migration" bugs.

---

## Pitfalls
- **`target_metadata` not set** → autogenerate produces empty migrations.
- **Models not imported in `env.py`** → Alembic doesn't know they exist → missing tables.
- **Keeping `create_all` in the app** → tables created outside Alembic, then the first migration fails with "table already exists".
- **Adding a non-nullable column without `server_default`** to a table with rows → the migration fails.
- **Running alembic from the wrong folder** → `No config file 'alembic.ini' found`. Run it where `alembic.ini` lives.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Start | `uv run alembic init migrations` · `target_metadata = Base.metadata` in `env.py` |
| New | `uv run alembic revision --autogenerate -m "msg"` → **read it** |
| Apply | `uv run alembic upgrade head` · `downgrade -1` |
| Inspect | `current` · `history` · `check` |
| SQLite | `render_as_batch=True` in `context.configure` |
| New column on a filled table | `server_default=...` or nullable |
| Rule | only Alembic changes the schema; never edit applied migrations |

---

## REPL explorations (use the terminal and `help`)
1. After `upgrade head`, what does `SELECT * FROM alembic_version` show? (`uv run python -c "import sqlite3; ..."`)
2. What does `alembic history --verbose` add?
3. Make a model change and run `alembic check` before generating. What happens?
4. What does `alembic downgrade base` do?
5. Open a migration: what does `down_revision` of the second one point to?

<details><summary>Answers</summary>

1. One row with the current revision id.
2. Dates, full messages and file paths.
3. It fails with "New upgrade operations detected".
4. Undoes **all** migrations: an empty database (plus `alembic_version`).
5. The id of the first migration. That's the chain.
</details>

---

## Drills (write every line yourself, no copy-paste)

Everything goes in `practice/docs_api/`. All the logic is yours.

### Drill 1: Beginner: initialise and first migration
**Goal:** the current schema under Alembic.

1. `alembic init migrations`, set `target_metadata` and `render_as_batch=True`.
2. Delete `docs.db`, remove `create_all` from the lifespan.
3. Generate and read the first migration. Apply it. Check with `alembic current`.
4. Start the API and create a workspace and a document: everything still works.

<details><summary>Hint 1</summary>If `import app.models` fails inside `env.py`, run alembic from `practice/docs_api`. Alembic adds the current folder to `sys.path` via `prepend_sys_path = .` in `alembic.ini`.</details>
<details><summary>Hint 2</summary>`render_as_batch=True` goes into both `run_migrations_offline` and `run_migrations_online`.</details>
<details><summary>Hint 3</summary>An empty `upgrade()` means `target_metadata` isn't set or the models weren't imported.</details>

### Drill 2: Intermediate: add an indexed column, upgrade, roll back
**Goal:** the full change cycle.

1. Add `summary` (nullable) and `word_count` (int, default 0, indexed) to `Document`. Generate, read and apply the migration.
2. The API fills `word_count` on create and update.
3. `alembic downgrade -1`: check the columns are gone (open the DB with `sqlite3` and run `PRAGMA table_info(documents)`).
4. `alembic upgrade head` again. Write in `practice/docs_api/MIGRATIONS.md` what each step did.

<details><summary>Hint 1</summary>`server_default="0"` for `word_count`.</details>
<details><summary>Hint 2</summary>`uv run python -c "import sqlite3; print(sqlite3.connect('docs.db').execute('PRAGMA table_info(documents)').fetchall())"`</details>
<details><summary>Hint 3</summary>`MIGRATIONS.md` is your own log: revision id, message, what changed, any manual steps.</details>

### Drill 3: Advanced: a data migration and settings-driven URL
**Goal:** production-style migrations.

1. `env.py` reads the URL from your `Settings` (add `database_url`, default `sqlite:///docs.db`).
2. A hand-written migration that fills `word_count` for existing rows (create a few documents **before** step 1 of Drill 2 to have data).
3. Rename `tags` to `labels`: autogenerate it, see the drop/add it produces, then fix it by hand to a real rename. Prove no data was lost.
4. Add `uv run alembic check` to your Day 29 `check.ps1`.

<details><summary>Hint 1</summary>`config.set_main_option("sqlalchemy.url", ...)` near the top of `env.py`.</details>
<details><summary>Hint 2</summary>`alembic revision -m "backfill word count"` creates an empty migration to fill in.</details>
<details><summary>Hint 3</summary>In batch mode: `batch_op.alter_column("tags", new_column_name="labels")`.</details>

### Expert stretch goals (optional)
1. Simulate two developers: create two migrations from the same head, see `alembic heads`, then `alembic merge heads`.
2. Write a pytest test that runs `upgrade head` and `downgrade base` on a temporary database (use Alembic's `command` API).
3. Run `alembic upgrade head --sql` and read the SQL it would run (offline mode).

---

## Self-check (tick honestly before saying "done")
- [ ] I can explain why `create_all` isn't enough for a real app.
- [ ] I can init Alembic and connect it to my models **without looking at this page**.
- [ ] I can generate, read, apply and roll back a migration.
- [ ] I know when autogenerate is wrong (renames, data).
- [ ] I can write a data migration by hand.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 39: Async FastAPI with async SQLAlchemy](day-39-async-sqlalchemy.md)
