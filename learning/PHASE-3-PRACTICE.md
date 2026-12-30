# Phase 3 Practice Files: Days 32–46

Every drill file for Phase 3, in the order you'll do them. All files already exist (empty) under
[`practice/`](../practice/), except files that a tool or your program creates (named in the notes).
Open the lesson, read the drill, then write the code in the file shown. The schedule is in [PHASE-3-PLAN.md](PHASE-3-PLAN.md).

**Tick a box** (`[ ]` → `[x]`) when that drill runs and you wrote it yourself.
Drill 1 alone is enough to finish a day. Drills 2 and 3 are a bonus.

## How to run things
Single-topic days run from the project folder, as in Phase 2 (`uv run practice/day32/first_async.py`).
The **docs API** (Days 35–45) runs from its own folder:
```powershell
cd practice/docs_api
uv run fastapi dev app/main.py     # the API, with /docs
uv run pytest                      # its tests
uv run alembic upgrade head        # migrations (from Day 38)
```
From Day 45 it has its own `pyproject.toml` and environment. The **capstone** (from Day 46) also runs from its own folder: `cd practice/capstone`.

> ⚠️ At the project root, always give pytest a folder (`uv run pytest practice/day24`). A bare `uv run pytest` there collects **every** practice folder, and files with the same name in different projects (e.g. two `test_models.py`) clash with an "import file mismatch" error.

---

## Day 32: asyncio basics · [lesson](lessons/day-32-asyncio-basics.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day32/first_async.py`](../practice/day32/first_async.py) | See concurrency with timers |
| [ ] | 2 | [`practice/day32/fetch_many.py`](../practice/day32/fetch_many.py) | Fetch 25 URLs, measure the speed-up |
| [ ] | 3 | [`practice/day32/blocking_trap.py`](../practice/day32/blocking_trap.py) | Prove what blocks the loop, then fix it |

Lesson demo: [`practice/day32/demo.py`](../practice/day32/demo.py).

## Day 33: `TaskGroup`, semaphores, timeouts · [lesson](lessons/day-33-taskgroup.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day33/taskgroup_basics.py`](../practice/day33/taskgroup_basics.py) | See `TaskGroup` succeed and fail |
| [ ] | 2 | [`practice/day33/bounded_fetch.py`](../practice/day33/bounded_fetch.py) | 5 at a time, 3 s per request |
| [ ] | 3 | [`practice/day33/pipeline_queue.py`](../practice/day33/pipeline_queue.py) | Producer/consumer with clean shutdown |

## Day 34: Concurrency strategy · [lesson](lessons/day-34-concurrency-strategy.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day34/cpu_bench.py`](../practice/day34/cpu_bench.py) | See the GIL with your own eyes |
| [ ] | 2 | [`practice/day34/io_bench.py`](../practice/day34/io_bench.py) | The same comparison for waiting work |
| [ ] | 3 | [`practice/day34/mixed.py`](../practice/day34/mixed.py) | One async program using all three tools |

## Review 5: Days 26–34 · [lesson](lessons/review-5-days-26-34.md)
| ✓ | Task | File | Goal |
|---|---|---|---|
| [ ] | From memory | [`practice/review5/site_sizes.py`](../practice/review5/site_sizes.py) | From a blank file: concurrent URL sizes CLI (Typer, settings, TaskGroup, logging, Rich) |

## Day 35: FastAPI basics · [lesson](lessons/day-35-fastapi-basics.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/docs_api/app/main.py`](../practice/docs_api/app/main.py) | A running API with health and hello |
| [ ] | 2 | [`practice/docs_api/app/schemas.py`](../practice/docs_api/app/schemas.py) + [`practice/docs_api/app/store.py`](../practice/docs_api/app/store.py) | The full documents CRUD, in memory |
| [ ] | 3 | [`practice/docs_api/app/errors.py`](../practice/docs_api/app/errors.py) | Keep HTTP out of your logic |

Project root: [`practice/docs_api/`](../practice/docs_api/) (Days 35–45). Setup: `uv add "fastapi[standard]"`. Run: `cd practice/docs_api; uv run fastapi dev app/main.py`. Try requests with [`practice/docs_api/requests.http`](../practice/docs_api/requests.http).

## Day 36: FastAPI dependencies · [lesson](lessons/day-36-fastapi-depends.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/docs_api/app/deps.py`](../practice/docs_api/app/deps.py) + [`practice/docs_api/app/settings.py`](../practice/docs_api/app/settings.py) | Pagination and settings as dependencies |
| [ ] | 2 | same files + `app/main.py` | A dependency chain with an auth check |
| [ ] | 3 | [`practice/docs_api/conftest.py`](../practice/docs_api/conftest.py) + [`practice/docs_api/tests/test_api.py`](../practice/docs_api/tests/test_api.py) | Test the API with overrides |

## Day 37: SQLAlchemy 2.0 · [lesson](lessons/day-37-sqlalchemy.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/docs_api/app/models.py`](../practice/docs_api/app/models.py) + [`practice/docs_api/scripts/try_models.py`](../practice/docs_api/scripts/try_models.py) | Models you create and query from a script |
| [ ] | 2 | [`practice/docs_api/app/db.py`](../practice/docs_api/app/db.py) + [`practice/docs_api/app/repository.py`](../practice/docs_api/app/repository.py) | A repository with CRUD and filters |
| [ ] | 3 | [`practice/docs_api/tests/test_repository.py`](../practice/docs_api/tests/test_repository.py) | The API on the database, tested |

Setup: `uv add sqlalchemy`. `docs.db` is created by the program.

## Day 38: Alembic · [lesson](lessons/day-38-alembic.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | `docs_api/migrations/` (created by `alembic init`) | First migration under Alembic |
| [ ] | 2 | [`practice/docs_api/MIGRATIONS.md`](../practice/docs_api/MIGRATIONS.md) | Indexed column: upgrade, roll back, log it |
| [ ] | 3 | a hand-written migration + `env.py` | Data migration, a real rename, URL from settings |

Setup: `uv add alembic`. Don't create `alembic.ini` or `migrations/` yourself: `alembic init` does.

## Day 39: Async SQLAlchemy · [lesson](lessons/day-39-async-sqlalchemy.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/docs_api/app/db.py`](../practice/docs_api/app/db.py) | Async engine, session and workspace routes |
| [ ] | 2 | [`practice/docs_api/app/repository.py`](../practice/docs_api/app/repository.py) | Everything async, eager loading, `lazy="raise"` |
| [ ] | 3 | [`practice/docs_api/scripts/n_plus_one.py`](../practice/docs_api/scripts/n_plus_one.py) + [`practice/docs_api/tests/test_async_repository.py`](../practice/docs_api/tests/test_async_repository.py) | Measure N+1; async tests |

Setup: `uv add "sqlalchemy[asyncio]" aiosqlite`.

## Day 40: Auth and middleware · [lesson](lessons/day-40-auth-middleware.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/docs_api/app/security.py`](../practice/docs_api/app/security.py) + [`practice/docs_api/app/routers/auth.py`](../practice/docs_api/app/routers/auth.py) | Users and password hashing |
| [ ] | 2 | [`practice/docs_api/app/deps.py`](../practice/docs_api/app/deps.py) | Login, tokens, protected routes |
| [ ] | 3 | [`practice/docs_api/tests/test_auth.py`](../practice/docs_api/tests/test_auth.py) | Ownership, request IDs, auth tests |

Setup: `uv add "pwdlib[argon2]" pyjwt`. Also [`practice/docs_api/app/routers/__init__.py`](../practice/docs_api/app/routers/__init__.py).

## Day 41: Integration tests · [lesson](lessons/day-41-integration-tests.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/docs_api/tests/conftest.py`](../practice/docs_api/tests/conftest.py) + [`practice/docs_api/tests/test_integration_workspaces.py`](../practice/docs_api/tests/test_integration_workspaces.py) | The fixture chain, a clean DB per test |
| [ ] | 2 | [`practice/docs_api/tests/test_integration_documents.py`](../practice/docs_api/tests/test_integration_documents.py) | The full document flow + coverage |
| [ ] | 3 | same files | Settings, time and speed |

## Day 42: Active recall day · [lesson](lessons/day-42-active-recall.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | Kata 1 | [`practice/day42/kata1.py`](../practice/day42/kata1.py) | Word statistics, no search (20 min) |
| [ ] | Kata 2 | [`practice/day42/kata2.py`](../practice/day42/kata2.py) | An expense ledger (30 min) |
| [ ] | Kata 3 | [`practice/day42/kata3.py`](../practice/day42/kata3.py) | A concurrent link checker (45 min) |
| [ ] | Refactor | [`practice/day42/REFACTOR.md`](../practice/day42/REFACTOR.md) | What you forgot + an old script refactored |

## Day 43: Background tasks · [lesson](lessons/day-43-background-tasks.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | `docs_api/app/` endpoints | A `BackgroundTasks` audit log (writes `logs/audit.jsonl`) |
| [ ] | 2 | [`practice/docs_api/app/webhooks.py`](../practice/docs_api/app/webhooks.py) + [`practice/docs_api/tests/test_webhooks.py`](../practice/docs_api/tests/test_webhooks.py) | A webhook worker with retries |
| [ ] | 3 | same files + a migration | Delivery records, signing, recovery |

## Day 44: Debugging and profiling · [lesson](lessons/day-44-debugging-profiling.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day44/buggy_report.py`](../practice/day44/buggy_report.py) + [`practice/day44/test_buggy_report.py`](../practice/day44/test_buggy_report.py) + [`practice/day44/NOTES.md`](../practice/day44/NOTES.md) | Type the buggy input, find 3 bugs with pdb |
| [ ] | 2 | same files | Profile and fix the slow function |
| [ ] | 3 | [`practice/day44/memory_check.py`](../practice/day44/memory_check.py) | Memory with `tracemalloc`, a post-mortem |

## Day 45: Docker and uv · [lesson](lessons/day-45-docker.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/docs_api/Dockerfile`](../practice/docs_api/Dockerfile) + [`practice/docs_api/.dockerignore`](../practice/docs_api/.dockerignore) | A first working image |
| [ ] | 2 | [`practice/docs_api/DOCKER.md`](../practice/docs_api/DOCKER.md) | Multi-stage, non-root, health check |
| [ ] | 3 | [`practice/docs_api/docker-compose.yml`](../practice/docs_api/docker-compose.yml) | API + PostgreSQL with compose |

First make `docs_api` standalone: `uv init --bare --no-workspace --name docs-api` (creates its `pyproject.toml`).

## Day 46: Checkpoint: capstone scaffold · [lesson](lessons/day-46-capstone-scaffold.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/capstone/ARCHITECTURE.md`](../practice/capstone/ARCHITECTURE.md) | The design on one page |
| [ ] | 2 | [`practice/capstone/.env.example`](../practice/capstone/.env.example) | Project created, tools configured |
| [ ] | 3 | [`practice/capstone/src/taskhook/main.py`](../practice/capstone/src/taskhook/main.py) + [`practice/capstone/src/taskhook/settings.py`](../practice/capstone/src/taskhook/settings.py) + [`practice/capstone/tests/integration/test_health.py`](../practice/capstone/tests/integration/test_health.py) | Walking skeleton, all checks green |

Run `uv init --package --name taskhook --no-workspace capstone` inside `practice/`. It creates `pyproject.toml` and `src/taskhook/__init__.py` (not pre-created on purpose) and keeps the empty files already there.

---

**Totals:** 47 drills and tasks to tick.
