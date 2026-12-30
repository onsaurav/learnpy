# 60-Day Python Fluency Roadmap (revised)

Based on "60-Day Python Mastery Roadmap" PDF (original: `doc/Python-practice-guide.pdf`), revised to close stdlib/idiom gaps.
Changes vs. the original are marked **[+]** (added) or **[~]** (moved/merged).

**Every topic is taught beginner → intermediate → advanced → expert.** "Day N" = topic N, not a
calendar day; split a topic across sittings whenever needed.

Daily rhythm: 5 min warm-up recall → 15–20 min theory → 30–45 min drill from a blank file.
Rules: 5-minute REPL rule · zero copy-paste · Pylance strict mode on.
Weekly habit **[~]**: once a week, read 1 file of well-written open-source Python
(httpx, FastAPI, Pydantic, Rich) and note 1 pattern to steal. (Replaces the old Day 52.)

---

## Phase 1 — Core Syntax, Data Structures & Idioms (Days 1–16)

Time, levels and review sessions: [PHASE-1-PLAN.md](PHASE-1-PLAN.md) · Drill files: [PHASE-1-PRACTICE.md](PHASE-1-PRACTICE.md) · Lessons: [lessons/](lessons/).

| Day | Topic | Key content |
|---|---|---|
| 01 | Project setup, uv, venv, REPL inspection | `uv init/add/run/sync`, `pyproject.toml`, `uv.lock`, `.venv`, `dir/help/type/vars`, PEP 8 naming |
| 02 | Strings, slicing, f-strings | `seq[start:stop:step]`, `strip/split/join/partition/removeprefix`, format spec mini-language, `f"{x=}"`, **[+]** `str` vs `bytes`, encode/decode |
| 03 | Lists, tuples, unpacking | list vs tuple, starred unpacking, **[+]** mutability, `is` vs `==`, aliasing, shallow vs deep copy, `sort` vs `sorted(key=, reverse=)` |
| 04 | Dicts & sets | `get/setdefault/pop/|`, `.items()`, set algebra, **[+]** hashability rules, insertion order |
| 05 | Pythonic loops & truthiness | `enumerate`, `zip(strict=True)`, truthiness, **[+]** `any/all`, `min/max(key=)`, `for…else`, walrus `:=` |
| 06 | Comprehensions & generator expressions | list/dict/set comps, nested comps, genexp in `sum/any`, when to use a loop instead |
| 07 | Functions & signatures | defaults, `*`/`/` markers, `*args/**kwargs`, mutable default trap, **[+]** LEGB scope, `global/nonlocal`, `lambda`, `functools.partial` |
| 08 | Exceptions & EAFP | `try/except/else/finally`, `raise … from e`, **[+]** custom exception hierarchies, `ExceptionGroup`/`except*` (intro) |
| 09 | Files: `pathlib`, **[+]** `json`, `csv` | `/` joining, `read_text/write_text`, `rglob`, `mkdir(parents, exist_ok)`, `json.load/dump`, `csv.DictReader/DictWriter`, encodings |
| 10 | **[+]** Text & time: `re`, `datetime`, `zoneinfo` | `re.search/match/fullmatch/findall/finditer/sub`, groups, named groups, flags, raw strings; aware vs naive datetimes, `timedelta`, `strftime/strptime`, `fromisoformat` |
| 11 | `collections` | `Counter`, `defaultdict`, `deque(maxlen)`, **[+]** `namedtuple`, `ChainMap` (brief) |
| 12 | Iterators, generators & `itertools` | **[+]** iterator protocol (`__iter__/__next__`, `iter/next`), `yield`, **[+]** `yield from`, lazy pipelines, `islice/chain/batched` |
| 13 | Context managers | `with`, `__enter__/__exit__`, `@contextmanager`, `suppress` |
| 14 | First-class functions, closures, decorators | closures, decorators with params, `functools.wraps`, `lru_cache`/`cache` |
| 15 | Modules, packages, imports | `sys.path`, `__init__.py`, absolute vs relative, `if __name__ == "__main__"`, `python -m` |
| 16 | **Checkpoint**: zero-search CLI tool | `argparse`, `pathlib`, `collections`, `json` — no browser |

## Phase 2 — OOP, Typing & Testing (Days 17–31)

Time, levels and review sessions: [PHASE-2-PLAN.md](PHASE-2-PLAN.md) · Drill files: [PHASE-2-PRACTICE.md](PHASE-2-PRACTICE.md) · Lessons: [lessons/](lessons/).

| Day | Topic | Key content |
|---|---|---|
| 17 | Classes, `self`, `@property`, **[+]** inheritance | class vs instance attrs, `_protected`, property setters, **[+]** `super()`, `@classmethod` (alt. constructors), `@staticmethod`, MRO basics |
| 18 | Dataclasses | `frozen`, `slots`, `field(default_factory=)`, `__post_init__`, `replace()`, `order=True` |
| 19 | Data model (dunder methods) | `__repr__/__str__/__len__/__iter__/__getitem__/__contains__/__eq__/__hash__`, `functools.total_ordering` |
| 20 | Type hints & static checking | built-in generics, `X | None`, `Callable`, `TypeAlias`/`type`, generics (`class Cache[K, V]`), `mypy --strict` |
| 21 | Protocols, **[+]** ABCs, composition | `typing.Protocol`, `abc.ABC/@abstractmethod`, when to use which |
| 22 | Enums, Literals, `match/case` | `StrEnum`, `Literal`, mapping/sequence/class patterns, guards |
| 23 | Pydantic v2 | `BaseModel`, `Field`, validators, `model_validate_json`, `ValidationError` |
| 24 | pytest basics | discovery, plain `assert`, `pytest.raises(match=)` |
| 25 | pytest fixtures, parametrize, mocking | `@fixture`, `parametrize`, `tmp_path`, `monkeypatch`, `unittest.mock` |
| R4 | **[+]** Review of 17–25 | recall quiz + build from a blank file ([lesson](lessons/review-4-days-17-25.md)) |
| 26 | Logging & typed config | `logging.getLogger(__name__)`, handlers/formatters, `pydantic-settings` |
| 27 | CLIs with Typer & Rich | commands, options, Rich tables/progress |
| 28 | REST clients with httpx | `httpx.Client`, timeouts, `raise_for_status`, parse into Pydantic |
| 29 | Ruff | `pyproject.toml` config, `UP/SIM/B/I` rule sets, `ruff format` |
| 30 | Mini-project A: Uptime monitor — domain | models, protocols, logic, 100% unit coverage |
| 31 | Mini-project B: Uptime monitor — integration | httpx + storage + Typer + Rich, `mypy --strict`, `ruff check` |

## Phase 3 — Concurrency, Async & Backend (Days 32–46)

Time, levels and review sessions: [PHASE-3-PLAN.md](PHASE-3-PLAN.md) · Drill files: [PHASE-3-PRACTICE.md](PHASE-3-PRACTICE.md) · Lessons: [lessons/](lessons/).

| Day | Topic |
|---|---|
| 32 | asyncio & the event loop — `async def`, `await`, `asyncio.run`, `gather` |
| 33 | Structured concurrency — `TaskGroup`, `Semaphore`, `asyncio.timeout` |
| 34 | asyncio vs threads vs processes — GIL, `to_thread`, `ThreadPoolExecutor`, `ProcessPoolExecutor` |
| R5 | **[+]** Review of 26–34 — recall quiz + build from a blank file ([lesson](lessons/review-5-days-26-34.md)) |
| 35 | FastAPI fundamentals — routes, models, `HTTPException`, `/docs` |
| 36 | FastAPI dependency injection — `Depends`, `yield` dependencies |
| 37 | SQLAlchemy 2.0 ORM — `DeclarativeBase`, `Mapped`, `mapped_column`, `select()` |
| 38 | Alembic migrations — autogenerate, upgrade, downgrade |
| 39 | Async FastAPI + async SQLAlchemy — `AsyncSession`, `selectinload` |
| 40 | Auth — password hashing, JWT, OAuth2 bearer, middleware |
| 41 | API integration tests — `ASGITransport`, `dependency_overrides` |
| 42 | Active recall & refactor session — 3 zero-search exercises + refactor old scripts |
| 43 | Background tasks & workers — `BackgroundTasks`, ARQ concepts |
| 44 | Debugging & profiling — `breakpoint()`, pdb, `cProfile`, `tracemalloc` |
| 45 | Docker + uv — multi-stage, non-root, compose with PostgreSQL |
| 46 | **Checkpoint**: capstone architecture & scaffold |

## Phase 4 — Capstone, Internals & Mastery (Days 47–60)

Time, levels and review sessions: [PHASE-4-PLAN.md](PHASE-4-PLAN.md) · Drill files: [PHASE-4-PRACTICE.md](PHASE-4-PRACTICE.md) · Lessons: [lessons/](lessons/).

| Day | Topic |
|---|---|
| 47 | Capstone: models & initial migration |
| 48 | Capstone: Pydantic contracts & async repositories |
| 49 | Capstone: domain services & unit tests |
| 50 | Capstone: routers & exception handlers |
| 51 | Capstone: JWT auth & async outbound integration |
| 52 | Capstone: full integration test suite (15+ tests, coverage) |
| 53 | Internals: descriptors (`__get__/__set__/__set_name__`), `__init_subclass__` |
| 54 | `ExitStack` & advanced itertools (`groupby`, `accumulate`, `pairwise`) |
| 55 | Performance & memory — `__slots__`, `timeit`, `tracemalloc`, algorithmic wins |
| 56 | Zero-search algorithm katas (hash maps, sliding window, intervals, graphs) |
| 57 | Structured LLM workflows — async streaming + Pydantic outputs |
| 58 | Capstone quality audit — `mypy --strict`, `ruff`, `pytest --cov` |
| 59 | Packaging, README, one-command setup |
| 60 | **Graduation**: 60-minute offline build |
