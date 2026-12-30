# Day 52: Capstone: The Full Integration Test Suite

**Time:** 2–3 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2 (fixtures), Drill 1 |
| 2 | Level 3 (webhooks end-to-end), Drill 2 |
| 3 | Level 4, coverage, Drill 3 |

**Today you will:**
- Test TaskHook through HTTP, with a real temporary database, 15+ tests.
- Test the webhook flow end-to-end without a real network.
- Read coverage, close the gaps that matter, and make the suite fast and reliable.

> Build day: this applies Day 41 to the capstone. Try every step from memory first.

---

## Warm-up (5 min, from Days 01–51, answer before opening)
1. Write the line that creates an in-memory `AsyncClient` for an ASGI app.
2. Why does in-memory SQLite need `StaticPool`?
3. Does `ASGITransport` run the lifespan?
4. How do you send form data (not JSON) with httpx?
5. What does `--cov-report=term-missing` add?

<details><summary>Answers</summary>

1. `httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")`.
2. So every session uses the same connection, hence the same in-memory database.
3. No. Use `with TestClient(app)`, or start what you need in fixtures, or use `asgi-lifespan`'s `LifespanManager`.
4. `data={...}` instead of `json={...}`.
5. The line numbers that never ran.
</details>

---

## Level 1: Beginner: the fixture plan

```
anyio_backend → "asyncio"
settings      → Settings(secret_key="test-" + 40 chars, database_url="sqlite+aiosqlite://", webhook_base_delay=0)
engine        → async engine (StaticPool) + create_all  → yield → dispose
app           → create_app(settings)   ← an app factory makes this easy
client        → AsyncClient over the app, with overrides for get_settings and get_session
user_headers  → register + token for alice
other_headers → register + token for bob
```

### Why an app factory
`def create_app(settings: Settings | None = None) -> FastAPI:` builds a fresh app each time. Tests get their own app
with their own settings, no global state shared between tests. `main.py` keeps `app = create_app()` for `fastapi run`.

### Step 1: The first tests
`tests/integration/test_auth.py`: register 201, duplicate 409, login OK, wrong password 401 (same message as unknown email), `/me` without token 401, expired token 401.
✅ `uv run pytest tests/integration -q` → 6 passed.

---

## Level 2: Intermediate: the task tests

Cover the contract, one behaviour per test:
| Area | Tests |
|---|---|
| CRUD | create 201 + body · get · patch only changes sent fields · delete 204 then 404 |
| Rules | complete → done · complete twice → 409 with `code: invalid_transition` · done → todo → 409 |
| Validation | parametrized 422s: empty title, priority 0/6, past due date, unknown status filter |
| Isolation | bob can't get, patch, complete or delete alice's task → 404 |
| Listing | status filter · each sort · limit/offset · total stays correct |

Helpers make tests short:
```python
async def make_task(client: httpx.AsyncClient, headers: dict[str, str], **fields: object) -> dict[str, object]:
    ...
```

---

## Level 3: Advanced: webhooks end-to-end

The worker would call real URLs. In tests, give the dispatcher an `httpx.AsyncClient` with a `MockTransport` that **records** requests:
```
received: list[httpx.Request] = []
def handler(request): received.append(request); return httpx.Response(200)
```
The app factory (or a dependency override) injects this client into the dispatcher.

### Waiting for background work
The worker runs concurrently. After `POST /tasks/{id}/complete`, wait until the queue is empty: `await dispatcher.queue.join()`
(add a `drain()` method). Never `sleep` and hope.

### End-to-end test
1. alice registers a webhook for `task.completed` (keep the secret from the response).
2. Create and complete a task.
3. `await dispatcher.drain()`.
4. `received` has **one** request: correct URL, event header, delivery id header, a signature that verifies with the secret.
5. `GET /v1/webhooks/{id}/deliveries` shows one `success` delivery with `attempts == 1`.

Then: a receiver returning 500 twice then 200 → `attempts == 3`, `success`. A receiver returning 400 → `failed`, `attempts == 1`.

### Lifespan in tests
If your dispatcher starts in the lifespan, run it in the fixture: `async with LifespanManager(app):` (`uv add --dev asgi-lifespan`),
or start and stop the dispatcher yourself in the fixture. Pick one and keep it simple.

---

## Level 4: Expert: a suite you trust
- **Speed:** whole suite under ~10 s. Lower Argon2 cost in tests (inject a cheap hasher), backoff 0, in-memory DB.
- **Independence:** run `uv run pytest -p no:cacheprovider -q` twice; run a single test alone (`-k`); both pass. Add `pytest-randomly` to shuffle order.
- **Coverage:** `uv run pytest --cov=taskhook --cov-report=term-missing --cov-fail-under=85`. The goal isn't 100%: it's that every error path a user can trigger is tested.
- **What not to test:** FastAPI's own validation details, SQLAlchemy itself, third-party libraries. Test **your** contract.
- **Contract snapshot:** store `app.openapi()` in `tests/openapi.json` and compare. Changing the API becomes a deliberate act.
- **CI:** these exact commands (`ruff`, `mypy`, `pytest --cov`) are what a pipeline runs on every push (Day 58).

---

## Pitfalls
- **Tests sharing one app or database** → order-dependent failures.
- **`sleep(0.5)` to wait for the worker** → slow and flaky. Drain the queue.
- **Real network calls in tests** → slow, flaky, and they may hit real services.
- **Asserting whole JSON bodies** with timestamps and ids → brittle. Check what matters.
- **Overrides not cleared** between tests → leaks. With an app factory, each test gets a fresh app anyway.
- **Testing through fakes only** → the fakes and the SQL repos disagree, and nobody notices. Today's tests use the real repos.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Factory | `create_app(settings)` → fresh app per test |
| Client | `AsyncClient(transport=ASGITransport(app=app), base_url="http://test")` |
| Users | `user_headers`, `other_headers` fixtures · isolation tests → 404 |
| Webhooks | `MockTransport` recording requests · `await dispatcher.drain()` · verify signature |
| Speed | cheap hasher · backoff 0 · in-memory DB |
| Coverage | `--cov=taskhook --cov-report=term-missing --cov-fail-under=85` |

---

## REPL explorations
1. `uv run pytest --collect-only -q | Measure-Object -Line` (PowerShell): how many tests do you have?
2. `uv run pytest --durations=5`: what are the slowest tests, and why?
3. Run with `-p randomly` (if installed) 3 times: any failures?
4. Which file has the lowest coverage, and is that a problem?
5. Break a rule on purpose in `services.py` (allow done → todo). Which tests fail: unit, integration, or both?

<details><summary>Answers</summary>

1. Your number; the goal is 15+ integration tests (plus the unit tests).
2. Usually register/login (password hashing) or anything waiting on the worker.
3. Hopefully none. If one fails, there's shared state to find.
4. Your answer. Low coverage on startup glue is fine; on services or error handlers it isn't.
5. Both, if your suites are good: the unit transition test and the integration 409 test.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/capstone/tests/`.

### Drill 1: Beginner: fixtures + `integration/test_auth.py`
- The fixture plan above in `tests/conftest.py` (with the app factory change in `main.py`).
- The 6 auth tests of Level 1.

<details><summary>Hint 1</summary>`create_app` takes the settings and stores them, then `dependency_overrides[get_settings] = lambda: settings`.</details>
<details><summary>Hint 2</summary>The session override uses the test engine's `async_sessionmaker`.</details>
<details><summary>Hint 3</summary>The token endpoint uses form fields `username` and `password`.</details>

### Drill 2: Intermediate: `integration/test_tasks.py`
- All rows of the Level 2 table: at least 12 tests including parametrized validation cases.
- Check the error body shape (`error.code`) for 404 and 409.

<details><summary>Hint 1</summary>A `make_task` helper and a `task` fixture (one task owned by alice) cut most of the setup.</details>
<details><summary>Hint 2</summary>For sorting tests, create 3 tasks with known priorities and due dates, then compare the id order.</details>
<details><summary>Hint 3</summary>`total` with `limit=2` on 3 tasks: 3, and `len(items) == 2`.</details>

### Drill 3: Advanced: `integration/test_webhooks.py` + coverage gate
- The end-to-end webhook tests of Level 3 (success, retry then success, 4xx failed, event filter, other user's webhook → 404).
- `--cov-fail-under=85` in `pyproject.toml` `addopts` (or a script), the whole suite under 10 s.
- Write the final numbers (tests, time, coverage) in `ARCHITECTURE.md` under "Quality".

<details><summary>Hint 1</summary>Make the recording transport a fixture so each test can choose the responses (a list of status codes to return in order).</details>
<details><summary>Hint 2</summary>Verify the signature in the test the same way a receiver would: recompute with the secret over `request.content`.</details>
<details><summary>Hint 3</summary>If `drain()` hangs, a job is missing its `task_done()`.</details>

### Expert stretch goals (optional)
1. Run the integration suite against PostgreSQL in Docker with an env var switch (`TEST_DATABASE_URL`).
2. The OpenAPI snapshot test.
3. A property-based test with Hypothesis (`uv add --dev hypothesis`) for `TaskFilters` → the repo never returns another user's task.

---

## Self-check (tick honestly before saying "done")
- [ ] 15+ integration tests, each testing one behaviour.
- [ ] I can write the client + DB + user fixtures **without looking at this page**.
- [ ] The webhook flow is tested end-to-end without network or sleeps.
- [ ] Coverage is 85%+ and every user-facing error path is tested.
- [ ] The suite is fast and order-independent.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 53: Descriptors and `__init_subclass__`](day-53-descriptors.md)
