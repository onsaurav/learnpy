# Phase 3 Plan: Days 32–46

Concurrency and web services: asyncio, FastAPI, SQLAlchemy, auth, testing, Docker, and the capstone design.

The detailed plan for Phase 3. [ROADMAP.md](ROADMAP.md) sets the topic order. This file adds
the time and the review sessions, and links to the full lesson for each day in [lessons/](lessons/).
The drill files are listed in [PHASE-3-PRACTICE.md](PHASE-3-PRACTICE.md).

## How the time works
- **1 sitting = about 45 minutes.** Do one a day if you can. Stop when it ends, even mid-topic.
- Each lesson starts with a small table showing what to do in each sitting.
- Every sitting starts with 5 minutes of recall from earlier days.
- Where a lesson says "2–3 sittings", the table below counts 3.

Drill 3 and the stretch goals are extra time. **Drill 1 alone is enough to finish a day.**

## Schedule

| Order | Topic | Sittings | Running total |
|---|---|---|---|
| 32 | [asyncio and the event loop](lessons/day-32-asyncio-basics.md) | 3 | 3 |
| 33 | [`TaskGroup`, semaphores, timeouts](lessons/day-33-taskgroup.md) | 2 | 5 |
| 34 | [Concurrency strategy](lessons/day-34-concurrency-strategy.md) | 2 | 7 |
| R5 | [Review of 26–34](lessons/review-5-days-26-34.md) | 1 | 8 |
| 35 | [FastAPI basics](lessons/day-35-fastapi-basics.md) | 3 | 11 |
| 36 | [FastAPI dependencies (`Depends`)](lessons/day-36-fastapi-depends.md) | 2 | 13 |
| 37 | [SQLAlchemy 2.0 ORM](lessons/day-37-sqlalchemy.md) | 3 | 16 |
| 38 | [Alembic migrations](lessons/day-38-alembic.md) | 2 | 18 |
| 39 | [Async SQLAlchemy, eager loading](lessons/day-39-async-sqlalchemy.md) | 2 | 20 |
| 40 | [Auth, password hashing, middleware](lessons/day-40-auth-middleware.md) | 3 | 23 |
| 41 | [Integration tests](lessons/day-41-integration-tests.md) | 2 | 25 |
| 42 | [Active recall and refactor](lessons/day-42-active-recall.md) | 3 | 28 |
| 43 | [Background tasks and workers](lessons/day-43-background-tasks.md) | 2 | 30 |
| 44 | [Debugging and profiling](lessons/day-44-debugging-profiling.md) | 2 | 32 |
| 45 | [Docker and uv](lessons/day-45-docker.md) | 3 | 35 |
| 46 | [Checkpoint: capstone architecture and scaffold](lessons/day-46-capstone-scaffold.md) | 2 | 37 |

**Total: 37 sittings, about 28 hours.**

| Your pace | Finishes in about |
|---|---|
| 7 sittings a week | 6 weeks |
| 5 sittings a week | 8 weeks |
| 3 sittings a week | 13 weeks |

---

## How you'll remember it
| When | What | Time |
|---|---|---|
| Next morning | Reread yesterday's cheat sheet | 3 min |
| Every sitting | Recall questions, before anything new | 5 min |
| Review / recall days | After 34 (Review 5); Day 42 is a recall day | 45+ min |
| Every week | Read ~100 lines of a library you use (httpx, FastAPI, Pydantic, Rich); note 1 pattern to steal | 20 min |
| Whenever you hesitate | It goes into Weak Spots and returns in later warm-ups | – |

## If you fall behind
1. Do only Beginner, Intermediate and Drill 1. Come back to Advanced in the next review.
2. Never skip a review or recall day. Skip a Drill 2 instead.
3. Missed a week? Reread the last two cheat sheets, then continue.
