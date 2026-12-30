# Day 60: Graduation: the 60-Minute Offline Build

**Time:** 1 sitting of 60 minutes (the build) + 1 sitting of 30–45 min (the retro)

| Sitting | You do |
|---|---|
| 1 | The rules, then the 60-minute build, timer on, offline |
| 2 | Self-review against the rubric, `RETRO.md`, plan what's next |

**Today you will:**
- Build a small but complete Python service from an empty folder in 60 minutes, **offline**.
- Prove to yourself that you can write idiomatic Python from memory.
- Look back at 60 days and decide what to practise next.

> No new theory today. This is the exam you set yourself on Day 1: "write it from memory, without Google or AI".

---

## Warm-up (10 min, from all 59 days, on paper, no checking)
1. Write the skeleton of a FastAPI app with a lifespan, one router and one dependency.
2. Write a Pydantic model with a validator and a computed field.
3. Write an async function that fetches 10 URLs, at most 3 at a time.
4. Write a pytest fixture that yields a temporary resource and cleans it up.
5. Write a dataclass with `slots`, `frozen`, and a default list.
6. Write a `match` statement over a tuple `(command, argument)`.

<details><summary>How to check</summary>

Don't look for "the" answer. After the build, compare with your own earlier code (Days 23, 33, 25, 18, 22, 35) and note what you forgot in `RETRO.md`.
For question 5, remember: `field(default_factory=list)`.
</details>

---

## The rules
1. **Offline:** turn off Wi-Fi after setup. No search, no AI, no lesson pages, no old code.
2. **Allowed:** the REPL, `help()`, `dir()`, `python -m pydoc`, `uv run <tool> --help`, tracebacks, and `/docs` of your own running app.
3. **Setup before the timer** (online, allowed): create the folder and pre-download packages so that `uv` works offline:
```powershell
cd practice/day60
uv init --package --name linkshelf --no-workspace .
uv add "fastapi[standard]" "sqlalchemy[asyncio]" aiosqlite pydantic-settings httpx typer
uv add --dev pytest pytest-cov ruff mypy
```
   ✅ `uv run python -c "import fastapi, sqlalchemy, httpx"` works. Now go offline.
4. **Timer: 60 minutes.** When it rings, stop, even if unfinished. Commit what you have.
5. Write **every** line yourself.

---

## The task: LinkShelf, a bookmark service

### Must have (aim to finish in ~45 min)
| # | Requirement |
|---|---|
| 1 | A `Link` model: `id`, `url` (valid URL), `title`, `tags: list[str]`, `created_at`, `last_status: int | None`. |
| 2 | SQLite storage through async SQLAlchemy, tables created at startup (no Alembic today). |
| 3 | `POST /links` (201; duplicate URL → 409), `GET /links?tag=&limit=&offset=`, `GET /links/{id}` (404), `DELETE /links/{id}` (204). |
| 4 | Pydantic schemas for in and out; tags stored lower-case and without duplicates. |
| 5 | Settings with a `database_url` from the environment. |
| 6 | 5+ pytest tests through HTTP, with a temporary database. |

### Should have (the remaining ~15 min)
| # | Requirement |
|---|---|
| 7 | `POST /links/check`: check all links concurrently with `httpx.AsyncClient`, a `Semaphore(5)` and a `TaskGroup`, store `last_status`, return a summary. A failed request stores `None` and doesn't stop the others. |
| 8 | A Typer CLI `linkshelf import FILE` reading one URL per line and adding them, skipping duplicates. |

### Could have (only if everything above is green)
| # | Requirement |
|---|---|
| 9 | `ruff check` and `mypy --strict` clean. |
| 10 | A request-ID middleware and logging. |

> 🧠 Plan for 3 minutes before typing: write the file list and the order on paper. Get a walking skeleton (`/health` + one test) running in the first 10 minutes.

---

## After the timer: self-review rubric
Score each line 0 (missing), 1 (partly), 2 (done well). Write the scores in `practice/day60/RETRO.md`.

| Area | What "2" looks like |
|---|---|
| Runs | `uv run fastapi dev` starts; `/docs` works |
| Must-haves 1–6 | all present and correct |
| Should-haves 7–8 | present, concurrent, robust to failures |
| Idiom | comprehensions, f-strings, `pathlib`, type hints everywhere, no bare `except` |
| Structure | schemas / models / repository / routes separated; thin routes |
| Tests | independent, readable, test the contract and error cases |
| Async | no blocking calls in `async def`; one shared HTTP client |
| Recall | how few times you needed `help()`, and for what |

**Total out of 16.** 12+ means fluency. Below 10 tells you exactly what to practise next, which is just as valuable.

---

## The retro (`practice/day60/RETRO.md`)
Answer honestly, in your own words:
1. Your rubric scores, and the total.
2. What you wrote **without hesitation** (your strengths now).
3. Every `help()` lookup you made, and anything you couldn't remember at all.
4. Compare with Day 01: pick one thing that felt hard then and easy now.
5. Your 3 weakest topics from PROGRESS.md "Weak Spots". Are they still weak?
6. Your plan for the next 30 days (see below). Pick **one** focus.

### What's next: pick one path
| Path | Good next steps |
|---|---|
| **Keep it sharp** | One kata a week from a blank file (Day 56 style). Rebuild LinkShelf in 45 min in a month. |
| **Go deeper into Python** | Read CPython's `asyncio`, `dataclasses`, `functools` source. Learn `typing` deeply (variance, `ParamSpec`, `TypeVarTuple`). |
| **Backend depth** | PostgreSQL in depth, a real task queue (ARQ/Celery), observability (OpenTelemetry), deploying TaskHook to a cloud host. |
| **Data** | Polars, DuckDB, NumPy; type-checked data pipelines. |
| **Open source** | Fix a small issue in a library you used (httpx, Typer, Rich, Pydantic): your weekly reading habit turned into a contribution. |
| **AI applications** | Extend Day 57: evaluations, tool use, agents with the Claude API, measured with your own eval sets. |

---

## Self-check (tick honestly before saying "done")
- [ ] I did the 60-minute build offline, without AI or search.
- [ ] I scored myself with the rubric and wrote `RETRO.md`.
- [ ] I updated Weak Spots with what the build revealed.
- [ ] I picked one path for the next 30 days and wrote its first step.
- [ ] 🎓 **60 days done.**

**Next:** tell your tutor **"done"**, then follow the path you picked. Come back to `learning/PROGRESS.md` any time: it remembers where you are.
