# Day 46: Checkpoint: Capstone Architecture and Scaffold

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2, write `ARCHITECTURE.md` (Drill 1) |
| 2 | Level 3 and 4, scaffold the project (Drills 2 and 3) |

**Today you will:**
- Design a real service on paper **before** writing code.
- Create a clean, standalone project with layers that each have one job.
- Set up the tooling (Ruff, mypy, pytest) so quality is checked from day one.

> Days 46–52 build **one** project: the capstone. Days 53–57 are deeper topics, and Days 58–59 come back to polish it.

---

## Warm-up (5 min, from Days 01–45, answer before opening)
1. What's the job of a repository class (Day 37)?
2. What does a `Protocol` let you do in tests (Day 21)?
3. Name the layers a request passes through in the docs API.
4. Where do HTTP status codes belong: in the service layer or the router?
5. What does `uv init --package` create that `uv init` doesn't?

<details><summary>Answers</summary>

1. Hide database access behind methods with plain names (`get`, `list`, `add`), so the rest of the code doesn't build queries.
2. Swap a real implementation for a fake one with the same methods, without inheritance.
3. Middleware → router (HTTP) → dependencies → (service) → repository → database, and back through the response model.
4. The router (or an exception handler). Services raise domain errors with no HTTP knowledge.
5. A `src/<name>/` package layout with an `__init__.py` and a `[project.scripts]` entry, built as an installable package.
</details>

---

## Level 1: Beginner: what you're building

### TaskHook: task & webhook automation API
Users manage **tasks**. When a task changes (created, completed, ...), TaskHook sends **webhooks** to URLs the user registered,
and records each **delivery**.

| Entity | Main fields |
|---|---|
| **User** | id, email (unique), hashed_password, is_active, created_at |
| **Task** | id, owner_id → User, title, description, status (`todo`/`doing`/`done`), priority (1–5), due_date, created_at, updated_at |
| **Webhook** | id, owner_id → User, url, events (which events it wants), secret, is_active |
| **Delivery** | id, webhook_id → Webhook, event, payload, status (`pending`/`success`/`failed`), attempts, last_error, created_at, delivered_at |

### User stories (the "what")
1. As a user, I can register and log in, and get a token.
2. I can create, list (filter by status, sort by due date, paginate), get, update and delete **my** tasks.
3. I can mark a task done. Completing a task twice is an error.
4. I can register webhooks for events (`task.created`, `task.updated`, `task.completed`, `task.deleted`).
5. When an event happens, each matching active webhook gets a signed POST, with retries.
6. I can see the deliveries of my webhooks and their status.

> You may pick your own domain instead (an inventory, a bookmark manager, ...), if it has: auth, 3+ related tables,
> one state change with rules, and one outbound integration. Tell your tutor, and keep the same day structure.

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Architecture** | How the code is split into parts, and which part may call which. |
| **Layer** | A group of modules with one job (HTTP, business rules, storage). |
| **Domain / business rules** | The rules of the problem itself ("a done task can't be completed again"), independent of HTTP or SQL. |
| **Service** | A class holding business rules. It uses repositories and raises domain errors. |
| **Dependency direction** | Outer layers know inner ones, never the other way round. |

---

## Level 2: Intermediate: the layers

```
            HTTP world                          │            core                    │   storage
 routers/ (FastAPI)  →  schemas.py (Pydantic)   │  services.py  →  errors.py         │  repositories.py → models.py → db.py
 deps.py (wiring)       security.py             │  (rules, no HTTP, no SQL)          │  (SQLAlchemy only)
 main.py (app, handlers, middleware, lifespan)  │                                    │
                                                │  webhooks/dispatcher.py (httpx)    │
```

| Module | Job | May import |
|---|---|---|
| `settings.py` | config from env | pydantic-settings |
| `db.py` | engine, session factory, `get_session` | settings |
| `models.py` | ORM tables | — |
| `schemas.py` | request/response contracts | — |
| `repositories.py` | queries | models |
| `errors.py` | domain exceptions (`TaskNotFound`, `TaskAlreadyDone`, ...) | — |
| `services.py` | business rules | repositories (via Protocols), errors, schemas |
| `security.py` | hashing, tokens | settings |
| `deps.py` | `Depends` wiring: sessions, current user, services | everything above |
| `routers/*.py` | HTTP endpoints, thin | deps, schemas |
| `main.py` | create the app, include routers, exception handlers → HTTP codes | everything |

### The rules
1. **Routers are thin:** parse input → call one service method → return a schema.
2. **Services know nothing about HTTP** (no `HTTPException`, no `Request`). They raise domain errors.
3. **Exception handlers** in `main.py` translate domain errors to status codes, in one place.
4. **Only repositories build SQL.**
5. **Services depend on Protocols**, so unit tests (Day 49) use in-memory fakes and run in milliseconds.

---

## Level 3: Advanced: the scaffold

### Step 1: Create the project
```powershell
cd practice
uv init --package --name taskhook --no-workspace capstone
cd capstone
```
✅ `practice/capstone/` with `pyproject.toml`, `README.md`, `src/taskhook/__init__.py`, and its **own** environment (not
part of the root `learnpy` project, because of `--no-workspace`). Some empty files may already be there; `uv init` keeps them.

### Step 2: Dependencies
```powershell
uv add "fastapi[standard]" "sqlalchemy[asyncio]" aiosqlite alembic pydantic-settings "pwdlib[argon2]" pyjwt httpx
uv add --dev pytest pytest-cov ruff mypy
```

### Step 3: Tool settings in `pyproject.toml`
Set Ruff (line length, rule sets from Day 29), mypy (`strict = true`, the pydantic plugin), and pytest
(`testpaths = ["tests"]`, `addopts = "-ra"`). You've written each of these before: do it from memory, then check with `help` or the tool's `--help`.

### Step 4: The folder layout
```
practice/capstone/
    ARCHITECTURE.md
    pyproject.toml   uv.lock   README.md   .env.example
    src/taskhook/
        __init__.py  main.py  settings.py  db.py  models.py  schemas.py
        repositories.py  services.py  errors.py  security.py  deps.py
        routers/  __init__.py  auth.py  tasks.py  webhooks.py
        webhooks/  __init__.py  dispatcher.py
    tests/
        conftest.py
        unit/  test_services.py
        integration/  test_auth.py  test_tasks.py  test_webhooks.py
```
> 🧠 `src/taskhook/webhooks/` (the package) and `routers/webhooks.py` (the module) are different things in different folders. That's fine.

### Step 5: A walking skeleton
The smallest app that works end-to-end: `main.py` with `GET /health`, a settings class, and one test. Then:
```powershell
uv run fastapi dev src/taskhook/main.py
uv run pytest
uv run ruff check .
uv run mypy src
```
✅ All four work. From now on, they must stay green at the end of every day.

---

## Level 4: Expert: design decisions to write down
An **ADR** (Architecture Decision Record) is a short note: context, decision, consequences. Write a few in `ARCHITECTURE.md`:
- **Sync or async?** (async: outbound webhooks and many waiting requests.)
- **SQLite or PostgreSQL?** (SQLite for dev and tests, PostgreSQL in Docker.)
- **How are webhooks delivered?** (in-process worker queue + delivery rows; a task queue later if needed.)
- **IDs:** integers or UUIDs? (UUIDs don't leak counts and are safe to expose; integers are simpler. Pick one, say why.)
- **Pagination:** offset (`limit`/`offset`) or cursor-based? (Offset is simpler; cursors are stable when data changes.)
- **Error format:** one JSON shape for every error, e.g. `{"error": {"code": "task_not_found", "message": "..."}}`.

Professional habit: **decide, write it down, move on.** You can change a decision later, with a new ADR.

---

## Pitfalls
- **Starting to code before the model is clear** → rework on Day 48.
- **Fat routers** (queries and rules inside endpoints) → untestable without HTTP.
- **Services importing FastAPI** → the rule is broken; unit tests now need an app.
- **Circular imports** between modules → a sign the dependency direction is wrong. `models` and `schemas` import nothing of yours.
- **Forgetting `--no-workspace`** → uv adds the capstone to the root project's workspace and mixes environments.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Create | `uv init --package --name taskhook --no-workspace capstone` |
| Layers | routers → services → repositories → models; schemas at the edge; errors in the core |
| Rules | thin routers · no HTTP in services · SQL only in repositories · handlers map errors to codes |
| Green checks | `pytest` · `ruff check .` · `ruff format --check .` · `mypy src` |
| ADR | context · decision · consequences |

---

## REPL explorations (use the terminal)
1. After `uv init --package`, what does `[project.scripts]` contain? What runs with `uv run taskhook`?
2. What is in `[build-system]`?
3. `uv tree`: which package pulls in `starlette`?
4. `uv run python -c "import taskhook; print(taskhook.__file__)"`: where does it point?
5. What does `uv run mypy --strict src` complain about in the generated `__init__.py`?

<details><summary>Answers</summary>

1. `taskhook = "taskhook:main"`: it calls the `main()` function in `__init__.py`.
2. The build backend (uv's own `uv_build`, or hatchling in some versions) used to build the package.
3. `fastapi`.
4. Into `src/taskhook/__init__.py`: the project is installed in editable mode.
5. Possibly nothing; if `main` lacks a return type, mypy strict asks for `-> None`.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/capstone/`.

### Drill 1: Beginner: `ARCHITECTURE.md`
**Goal:** the design on one page.

**Requirements:**
- The entities with their fields and types, and the relationships (draw an ASCII diagram).
- Every endpoint: method, path, request schema, response schema, status codes, auth needed or not.
- The layers and the import rules, in your own words.
- At least 4 ADRs.

<details><summary>Hint 1</summary>A table per entity, and one table listing all endpoints, is enough.</details>
<details><summary>Hint 2</summary>Don't forget the error codes per endpoint: 401, 404, 409, 422.</details>
<details><summary>Hint 3</summary>Write the task status rules as a small table: from → to → allowed?</details>

### Drill 2: Intermediate: project and tooling
**Goal:** the project created, tools configured from memory.

**Requirements:** Level 3 steps 1–4. All folders and empty modules in place. Ruff, mypy (strict) and pytest configured in `pyproject.toml`.
`.env.example` lists every setting with a safe example value.

<details><summary>Hint 1</summary>`uv run ruff check --show-settings` shows what Ruff actually uses.</details>
<details><summary>Hint 2</summary>mypy's pydantic plugin: `plugins = ["pydantic.mypy"]`.</details>
<details><summary>Hint 3</summary>An empty `tests/__init__.py` is not needed with pytest's default import mode; keep test file names unique.</details>

### Drill 3: Advanced: walking skeleton
**Goal:** everything green, end-to-end.

**Requirements:**
- `settings.py` (with `SecretStr`, `get_settings` cached), `main.py` with a lifespan, the request-ID middleware (Day 40), `GET /health` returning the app version.
- `tests/conftest.py` with an async client fixture and `tests/integration/test_health.py`.
- All four checks of Level 3 step 5 green. Commit with the message `capstone: walking skeleton`.

<details><summary>Hint 1</summary>`importlib.metadata.version("taskhook")` gives the version from `pyproject.toml`.</details>
<details><summary>Hint 2</summary>The middleware and logging setup can be copied **by retyping** from your Day 40 code, improving as you go.</details>
<details><summary>Hint 3</summary>Run `fastapi dev` from `practice/capstone` with the path `src/taskhook/main.py`.</details>

### Expert stretch goals (optional)
1. Add a `pre-commit` config running Ruff and mypy before each commit.
2. Write an import-rule test: parse `services.py` with `ast` and fail if it imports `fastapi`.
3. Add a `Makefile`-style `tasks.ps1` with `check`, `test`, `run` commands.

---

## Self-check (tick honestly before saying "done")
- [ ] I can explain each layer's job and the import rules **without looking at this page**.
- [ ] `ARCHITECTURE.md` covers entities, endpoints, errors and at least 4 decisions.
- [ ] The project exists with its own environment, and tools are configured.
- [ ] `pytest`, `ruff`, `mypy` and `fastapi dev` all work on the skeleton.
- [ ] Drill 1 done. (Drills 2–3 are a bonus, but needed before Day 47.)

**Next:** [Day 47: Capstone: models and the first migration](day-47-capstone-models.md)
