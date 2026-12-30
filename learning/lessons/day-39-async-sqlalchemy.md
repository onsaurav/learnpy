# Day 39: End-to-End Async: FastAPI + Async SQLAlchemy

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2, Drill 1 |
| 2 | Level 3, Drill 2, then Drill 3 if time allows |

**Today you will:**
- Make database calls non-blocking, from the HTTP request all the way to SQL.
- Load related rows efficiently, and avoid the "N+1 queries" trap.
- Understand why lazy loading breaks in async code, and how to avoid it.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Setup (once)
```powershell
uv add "sqlalchemy[asyncio]" aiosqlite
```
- `aiosqlite` is an async driver for SQLite. For PostgreSQL you'd use `asyncpg` (Day 45).
- The `[asyncio]` part matters. It installs `greenlet`, which SQLAlchemy's async layer needs. Without it:
  `ImportError: The SQLAlchemy asyncio module requires that the Python 'greenlet' library is installed.`

---

## Warm-up (5 min, from Days 01–38, answer before opening)
1. What happens to every request when an `async def` endpoint calls blocking code (Day 32)?
2. What does `session.scalars(select(M)).all()` return?
3. What does `expire_on_commit=False` do?
4. What does `async with` do differently from `with`?
5. How many SQL queries does `GET /workspaces/{id}/documents` run now? (You counted it on Day 37.)

<details><summary>Answers</summary>

1. They all wait: the single event loop thread is blocked.
2. A list of model objects.
3. Keeps loaded attributes usable after `commit()`, without reloading from the database.
4. Its setup and cleanup can `await`.
5. Your number. Often 1 for the workspace plus 1 per document for any relationship you touched.
</details>

---

## Level 1: Beginner: the async versions

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Async driver** | A database library whose calls you `await`: `aiosqlite`, `asyncpg`. |
| **`AsyncSession`** | The async version of `Session`. Database calls are `await`ed. |
| **Lazy loading** | Loading a relationship only when you first access it, with an extra query. |
| **Eager loading** | Loading related rows up front, together with the main query. |
| **N+1 problem** | 1 query for a list, then 1 more query for **each** item's relationship. |

### Sync vs async, side by side
| Sync (Day 37) | Async (today) |
|---|---|
| `create_engine("sqlite:///docs.db")` | `create_async_engine("sqlite+aiosqlite:///docs.db")` |
| `sessionmaker(engine, ...)` | `async_sessionmaker(engine, expire_on_commit=False)` |
| `with SessionLocal() as s:` | `async with SessionLocal() as s:` |
| `s.get(M, 1)` | `await s.get(M, 1)` |
| `s.scalars(stmt).all()` | `(await s.scalars(stmt)).all()` |
| `s.execute(stmt)` | `await s.execute(stmt)` |
| `s.add(obj)` | `s.add(obj)` (no await: it only marks the object) |
| `s.delete(obj)` | `await s.delete(obj)` |
| `s.commit()` | `await s.commit()` |
| `s.refresh(obj)` | `await s.refresh(obj)` |

Models (`Base`, `Mapped`, `mapped_column`) and `select()` statements **don't change at all**. Only the engine, the session and the `await`s do.

### Step 1: `app/db.py`, async
```python
from collections.abc import AsyncIterator
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

engine = create_async_engine("sqlite+aiosqlite:///docs.db")
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)

async def get_session() -> AsyncIterator[AsyncSession]:
    async with SessionLocal() as session:
        yield session
```

### Step 2: An async repository method
```python
class DocumentRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, doc_id: int) -> Document:
        doc = await self.session.get(Document, doc_id)
        if doc is None:
            raise DocumentNotFound(doc_id)
        return doc
```

### Step 3: An async endpoint
```python
@app.get("/documents/{doc_id}")
async def get_document(doc_id: int, repo: DocumentRepoDep) -> DocumentOut:
    return await repo.get(doc_id)
```
✅ The API works exactly as before. The difference: while one request waits for the database, the same thread serves others.

---

## Level 2: Intermediate: the lazy-loading trap

### What goes wrong
```python
@app.get("/workspaces/{ws_id}")
async def get_workspace(ws_id: int, session: SessionDep) -> WorkspaceOut:
    ws = await session.get(Workspace, ws_id)
    return ws          # WorkspaceOut includes "documents"
```
✅ (as in "you should see"): `sqlalchemy.exc.MissingGreenlet: greenlet_spawn has not been called; can't call await_only() here.`

Why: Pydantic reads `ws.documents`. That's a lazy relationship, so SQLAlchemy wants to run a query **right now**,
inside a normal attribute access. In async code, I/O must be `await`ed, and you can't `await` inside an attribute access.

> 🧠 In async SQLAlchemy, **load relationships up front**, explicitly. Never rely on lazy loading.

### The fix: eager loading with `selectinload`
```python
from sqlalchemy.orm import selectinload

stmt = select(Workspace).where(Workspace.id == ws_id).options(selectinload(Workspace.documents))
ws = (await session.scalars(stmt)).one_or_none()
```
`selectinload` runs a **second** query: `SELECT ... FROM documents WHERE workspace_id IN (...)`, and fills
`ws.documents` before you return. 2 queries in total, whatever the number of documents.

| Loader | How | Good for |
|---|---|---|
| `selectinload(Model.rel)` | a second `SELECT ... WHERE id IN (...)` | lists ("one-to-many"): usually the best default |
| `joinedload(Model.rel)` | a `JOIN` in the same query | single related objects ("many-to-one") |
| `raiseload("*")` | raise an error on **any** lazy load | catching mistakes during development |

### Making mistakes loud: `lazy="raise"`
```python
documents: Mapped[list["Document"]] = relationship(back_populates="workspace", lazy="raise")
```
Now forgetting `selectinload` gives a clear `InvalidRequestError: 'Workspace.documents' is not available due to lazy='raise'`
instead of a confusing greenlet error. Good default for async projects.

---

## Level 3: Advanced: N+1, startup and tests

### Seeing N+1 with `echo=True`
```python
docs = (await session.scalars(select(Document))).all()
for doc in docs:
    print(doc.workspace.name)      # sync: 1 extra query per document; async: an error
```
With 50 documents, the sync version runs 51 queries. With `.options(joinedload(Document.workspace))`, it runs 1.
This matters even in sync code: N+1 is one of the most common performance bugs in ORM apps.

### Engine lifecycle in the app
```python
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    yield
    await engine.dispose()      # close all pooled connections at shutdown
```

### Alembic stays sync
The simplest setup: the **app** uses `sqlite+aiosqlite:///docs.db`, and **Alembic** keeps the sync URL `sqlite:///docs.db`.
Same file, two drivers. (Alembic also has an async template, `alembic init -t async`, if you ever need it.)

### Async tests
Use `pytest`'s **anyio** plugin, which comes with FastAPI's dependencies:
```python
import pytest

@pytest.mark.anyio
async def test_get_missing_document(repo: DocumentRepository) -> None:
    with pytest.raises(DocumentNotFound):
        await repo.get(999)
```
plus, once in `conftest.py`:
```python
@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"
```
Async fixtures are written with `async def` and `yield`, and are used by `@pytest.mark.anyio` tests.

---

## Level 4: Expert: professional notes
- **Is async worth it?** For APIs that mostly wait on a database or other services: yes, under load. For a small internal tool,
  sync SQLAlchemy with `def` endpoints (run in FastAPI's thread pool) is simpler and fine.
- **Never mix:** a sync `Session` inside an `async def` endpoint blocks the loop.
- **`AsyncAttrs`:** add it to `Base` and you can `await ws.awaitable_attrs.documents` for a one-off lazy load. Use sparingly.
- **`session.run_sync(func)`** runs sync ORM code inside an async session, for code you can't convert yet.
- **Connection pools:** `create_async_engine(url, pool_size=10, max_overflow=20)` for PostgreSQL. SQLite ignores most pool settings.
- **One session per request** still applies. Never share an `AsyncSession` between concurrent tasks: it's not safe for concurrent use.
- **`expire_on_commit=False`** is essential in async: after a commit, an expired attribute would trigger a lazy load → error.

---

## Pitfalls
- **Forgetting `await`** on `session.get`, `scalars`, `execute`, `commit`, `delete` → you get a coroutine instead of a result.
- **Writing `await session.scalars(stmt).all()`** → wrong order. It's `(await session.scalars(stmt)).all()`.
- **`MissingGreenlet`** → a lazy load happened. Add `selectinload`/`joinedload`, or set `lazy="raise"` to find it.
- **Sharing one `AsyncSession` in `asyncio.gather`** → errors about concurrent operations. One session per task.
- **The async URL in `alembic.ini`** without the async env template → errors. Keep Alembic on the sync URL.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Engine | `create_async_engine("sqlite+aiosqlite:///docs.db")` |
| Sessions | `async_sessionmaker(engine, expire_on_commit=False)` · `async with SessionLocal() as s: yield s` |
| Awaits | `await s.get` · `(await s.scalars(stmt)).all()` · `await s.execute` · `await s.commit()` · `await s.delete(obj)` |
| No await | `s.add(obj)` |
| Eager | `.options(selectinload(M.items))` (lists) · `joinedload(M.parent)` (single) |
| Safety | `relationship(..., lazy="raise")` |
| Tests | `@pytest.mark.anyio` + `anyio_backend` fixture returning `"asyncio"` |

---

## REPL explorations (use `echo=True`, `python -m asyncio`, `help`)
1. With `echo=True`, how many queries does `selectinload(Workspace.documents)` run for 3 workspaces?
2. What does `print(select(Document).options(joinedload(Document.workspace)))` show?
3. What error do you get without `selectinload` and with `lazy="raise"`?
4. What type is `session.scalars(stmt)` before awaiting?
5. What does `await session.scalar(select(func.count()).select_from(Document))` return?

<details><summary>Answers</summary>

1. 2: one for the workspaces, one `IN (...)` query for all their documents.
2. The SQL with a `LEFT OUTER JOIN workspaces ...`.
3. `InvalidRequestError: 'Workspace.documents' is not available due to lazy='raise'`.
4. A coroutine.
5. The number of documents (an `int`).
</details>

---

## Drills (write every line yourself, no copy-paste)

Everything goes in `practice/docs_api/`. All the logic is yours.

### Drill 1: Beginner: async engine, session and one route
**Goal:** the first async path through the app.

1. `app/db.py` with the async engine, `async_sessionmaker` and `get_session`.
2. Convert `WorkspaceRepository` to async, and the `/workspaces` routes to `async def`.
3. Dispose the engine in the lifespan.
4. Check in `/docs` that creating and listing workspaces works.

<details><summary>Hint 1</summary>`SessionDep = Annotated[AsyncSession, Depends(get_session)]`.</details>
<details><summary>Hint 2</summary>Every repository method becomes `async def` and every database call gets an `await`.</details>
<details><summary>Hint 3</summary>`IntegrityError` handling stays the same, with `await self.session.rollback()`.</details>

### Drill 2: Intermediate: everything async, with eager loading
**Goal:** the whole API async, with no lazy loads.

1. Convert `DocumentRepository` and every document route.
2. Set `lazy="raise"` on both sides of the relationship.
3. `GET /workspaces/{id}` returns the workspace **with** its documents (`selectinload`).
   `GET /documents` returns each document **with** its workspace name (`joinedload`).
4. With `echo=True`, count the queries of both endpoints and write the numbers in a comment.

<details><summary>Hint 1</summary>A response model `WorkspaceWithDocuments(WorkspaceOut)` with `documents: list[DocumentOut]`.</details>
<details><summary>Hint 2</summary>For the workspace name, a response field `workspace_name` can be filled from `doc.workspace.name` once it's loaded.</details>
<details><summary>Hint 3</summary>If you see `MissingGreenlet`, find which attribute was read, and load it in the query.</details>

### Drill 3: Advanced: `scripts/n_plus_one.py` + async tests
**Goal:** measure N+1 and test the async repository.

1. A script that creates 1 workspace with 200 documents, then lists all documents with their workspace names three ways:
   **sync** session with lazy loading, sync with `joinedload`, async with `joinedload`. Count queries with an event listener
   (`event.listen(engine.sync_engine, "before_cursor_execute", ...)`) and print count and time for each.
2. `tests/test_async_repository.py` with `@pytest.mark.anyio`, an async in-memory engine fixture, and tests for create, get, not found and list filters.
3. Update `tests/test_api.py` so the session override yields an `AsyncSession`.

<details><summary>Hint 1</summary>The listener function takes `(conn, cursor, statement, parameters, context, executemany)` and increases a counter.</details>
<details><summary>Hint 2</summary>For the in-memory async engine: `create_async_engine("sqlite+aiosqlite://", poolclass=StaticPool)`, then `async with engine.begin() as conn: await conn.run_sync(Base.metadata.create_all)`.</details>
<details><summary>Hint 3</summary>`TestClient` works with async endpoints too. Only the override function changes to an async generator.</details>

### Expert stretch goals (optional)
1. Add `AsyncAttrs` and use `awaitable_attrs` once, then explain in a comment why you'd still prefer `selectinload`.
2. Fetch 3 independent things concurrently in one endpoint, each with **its own** session, using a `TaskGroup` (Day 33).
3. Add a `/documents/search?q=` using SQLite's `LIKE` and compare its time with 10 000 documents, with and without an index.

---

## Self-check (tick honestly before saying "done")
- [ ] I can set up an async engine, sessionmaker and session dependency **without looking at this page**.
- [ ] I know which session calls need `await`.
- [ ] I can explain `MissingGreenlet` and fix it with eager loading.
- [ ] I can explain the N+1 problem and measure it.
- [ ] I can write async tests with `@pytest.mark.anyio`.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 40: Authentication, password hashing and middleware](day-40-auth-middleware.md)
