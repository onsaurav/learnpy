# Day 41: Integration Testing the API

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2, Drill 1 |
| 2 | Level 3, Drill 2, then Drill 3 if time allows |

**Today you will:**
- Test the whole app through HTTP, with a real (temporary) database.
- Replace parts of the app in tests with `dependency_overrides`.
- Build fixtures that make each test short, fast and independent.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–40, answer before opening)
1. What does a fixture with `yield` do after the test (Day 25)?
2. Fixture scopes: name three. Which one is the default?
3. What goes in `conftest.py`?
4. What does `app.dependency_overrides[get_session] = fake` do (Day 36)?
5. How do you mark an async test (Day 39)?

<details><summary>Answers</summary>

1. Runs cleanup (teardown), even if the test failed.
2. `function` (default), `class`, `module`, `package`, `session`.
3. Fixtures shared by all tests in that folder and below, found automatically.
4. Whenever an endpoint asks for `get_session`, FastAPI calls `fake` instead.
5. `@pytest.mark.anyio` and an `anyio_backend` fixture returning `"asyncio"`.
</details>

---

## Level 1: Beginner: what an integration test is

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Unit test** | Tests one small piece alone (a function, a class), with fakes around it. |
| **Integration test** | Tests several real pieces together: HTTP → routing → validation → database → response. |
| **Test isolation** | Each test starts from a clean state and doesn't depend on others. |
| **`ASGITransport`** | Lets `httpx` call your app **in memory**, without a real server or network. |
| **Arrange / Act / Assert** | Set up data → do the one thing → check the result. |

### Why both kinds
Unit tests are fast and pin down logic. Integration tests catch what unit tests can't: a wrong status code, a missing
`await`, a route not registered, a response model leaking a field, a migration that doesn't match the model.

### Two ways to call the app
| Client | Style | When |
|---|---|---|
| `fastapi.testclient.TestClient(app)` | normal `def` tests | simplest. Fine for most suites, even with async endpoints |
| `httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")` | `async def` tests | when the test itself must `await` things (async fixtures, async DB checks) |

### Step 1: The first async integration test
```python
@pytest.mark.anyio
async def test_health(client: httpx.AsyncClient) -> None:
    response = await client.get("/health")
    assert response.status_code == 200
```
with a fixture in `tests/conftest.py`:
```python
@pytest.fixture
async def client() -> AsyncIterator[httpx.AsyncClient]:
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as c:
        yield c
```
✅ `1 passed`.

---

## Level 2: Intermediate: a real database per test

### The plan
1. A **test engine** with an in-memory SQLite database (`sqlite+aiosqlite://`, `StaticPool`, so all sessions share one connection).
2. Create all tables at the start of each test, drop them at the end → every test starts empty.
3. Override `get_session` to hand out sessions from the test engine.

### Step 1: Fixtures, layer by layer
```
engine fixture         → create_async_engine(...), create_all, yield, dispose
session_factory        → async_sessionmaker(engine, expire_on_commit=False)
client fixture         → override get_session, yield AsyncClient, clear overrides
auth_headers fixture   → register + log in a user via the API, return the headers
```
Each fixture asks for the one before it, as a parameter. pytest builds the chain for you.

### Step 2: The override
```python
async def override_get_session() -> AsyncIterator[AsyncSession]:
    async with session_factory() as session:
        yield session

app.dependency_overrides[get_session] = override_get_session
...
app.dependency_overrides.clear()        # in the fixture's teardown: always
```

### Step 3: Tests read like a story
```python
@pytest.mark.anyio
async def test_create_then_get_document(client, auth_headers) -> None:
    ws = (await client.post("/workspaces", json={"name": "Docs"}, headers=auth_headers)).json()
    created = await client.post(f"/workspaces/{ws['id']}/documents", json={...}, headers=auth_headers)
    assert created.status_code == 201
    got = await client.get(f"/documents/{created.json()['id']}", headers=auth_headers)
    assert got.json()["title"] == "Intro"
```

### Parametrize the error cases
```python
@pytest.mark.parametrize(("payload", "status"), [({"name": ""}, 422), ({}, 422), ({"name": "x" * 200}, 422)])
```
One test function, many cases, each reported separately.

---

## Level 3: Advanced: details that bite

### `ASGITransport` does **not** run the lifespan
Startup and shutdown code (Day 35) doesn't run. Either set up what you need in fixtures (usual), or use
`with TestClient(app) as client:` which **does** run the lifespan.

### Settings in tests
Override the settings dependency too (`app.dependency_overrides[get_settings] = lambda: Settings(secret_key=..., ...)`),
or set environment variables with `monkeypatch.setenv` **before** the settings are first created. Remember `@lru_cache` on
`get_settings`: call `get_settings.cache_clear()` if you change env vars.

### Controlling time
For "expired token" tests, don't sleep. Create a token with `exp` in the past directly, using your own `create_access_token`
with a negative lifetime, or pass "now" in as a parameter.

### Speed
- Session-scoped engine + transaction rollback per test is faster than create/drop for each test. With SQLite in memory, create/drop is already fast. Keep it simple.
- Argon2 is slow on purpose. In tests, override the hasher with cheaper settings, or accept ~50 ms per register.
- `pytest --durations=5` shows the slowest tests.

### Coverage
```powershell
uv run pytest --cov=app --cov-report=term-missing
```
Look at the "Missing" column: those lines never ran in any test. Aim for the error paths, not 100%.

---

## Level 4: Expert: professional notes
- **Test the contract, not the implementation:** status codes, response bodies, headers. Then refactoring inside doesn't break tests.
- **The test pyramid:** many fast unit tests, fewer integration tests, very few end-to-end. Integration tests are your safety net for wiring.
- **SQLite vs production database:** SQLite tests are fast but miss PostgreSQL-only behaviour. Professional suites run against
  the real database in CI (a Docker service, Day 45) at least sometimes.
- **Factories:** a small helper `make_user(client, email=...)` beats copying setup into every test.
- **Flaky tests** (pass sometimes) usually come from shared state, time or ordering. Run `pytest -p no:randomly` vs random
  order plugins to find them. Never "just rerun".
- **Snapshot of OpenAPI:** a test that compares `app.openapi()` to a stored file catches accidental API changes.

---

## Pitfalls
- **Forgetting `dependency_overrides.clear()`** → overrides leak into the next test.
- **Using the real `docs.db`** in tests → tests change your dev data and depend on each other.
- **In-memory SQLite without `StaticPool`** → each connection gets its **own** empty database → "no such table".
- **Expecting lifespan code to run with `ASGITransport`** → it doesn't.
- **Asserting on the full JSON** including generated ids and timestamps → brittle. Check the fields that matter.
- **One giant test** doing everything → when it fails, you don't know what broke. One behaviour per test.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Async client | `httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")` |
| Sync client | `TestClient(app)` · `with TestClient(app) as c:` runs lifespan |
| Marker | `@pytest.mark.anyio` + `anyio_backend` fixture |
| Test DB | `create_async_engine("sqlite+aiosqlite://", poolclass=StaticPool)` + `run_sync(Base.metadata.create_all)` |
| Override | `app.dependency_overrides[dep] = fake` · `.clear()` in teardown |
| Many cases | `@pytest.mark.parametrize(("a", "b"), [...])` |
| Coverage | `pytest --cov=app --cov-report=term-missing` |

---

## REPL explorations (experiments in a test file and `help`)
1. Remove `StaticPool` from the test engine. What error do the tests show?
2. Put a `print` in the lifespan and run an `ASGITransport` test with `-s`. Is it printed?
3. What does `pytest --fixtures tests/` list?
4. What does `pytest -k "auth and not expired"` select?
5. What does `pytest --lf` do?

<details><summary>Answers</summary>

1. `no such table: ...`: the tables were created on a different connection (a different in-memory database).
2. No. With `with TestClient(app):` it is.
3. All available fixtures, including yours from `conftest.py` with their docstrings.
4. Tests whose names contain "auth" but not "expired".
5. Reruns only the tests that failed last time.
</details>

---

## Drills (write every line yourself, no copy-paste)

Everything goes in `practice/docs_api/tests/`. All the logic is yours.

### Drill 1: Beginner: the fixture chain
**Goal:** a clean database for every test.
**File:** `tests/conftest.py` (replace the Day 36 version), `tests/test_integration_workspaces.py`.

**Requirements:**
- Fixtures: `anyio_backend`, `engine`, `client` (with the session override), `auth_headers`.
- Tests: create a workspace → 201; list shows it; duplicate name → 409; no token → 401.
- Run twice in a row: both runs pass (no leftover data).

<details><summary>Hint 1</summary>Async fixtures are plain `async def` + `yield` with `@pytest.fixture`. The anyio plugin runs them.</details>
<details><summary>Hint 2</summary>`async with engine.begin() as conn: await conn.run_sync(Base.metadata.create_all)`.</details>
<details><summary>Hint 3</summary>`auth_headers` calls `/auth/register` and `/auth/token` through `client`. Note that the token endpoint takes **form** data: `data={"username": ..., "password": ...}`, not `json=`.</details>

### Drill 2: Intermediate: the full document flow
**Goal:** cover the main paths and errors.
**File:** `tests/test_integration_documents.py`.

**Requirements:**
- Create, get, list with filters, update (PATCH), delete → then get gives 404.
- Validation errors with `parametrize` (at least 4 cases) → 422.
- Two users: user B can't see or delete user A's document → 404.
- `uv run pytest --cov=app --cov-report=term-missing`: write the coverage % in a comment at the top of the file.

<details><summary>Hint 1</summary>A second fixture `other_auth_headers` for user B, registered with a different email.</details>
<details><summary>Hint 2</summary>A small async helper `create_document(client, headers, **fields)` keeps tests short.</details>
<details><summary>Hint 3</summary>Look at "Missing" lines and add tests for the error branches you see.</details>

### Drill 3: Advanced: settings, time and speed
**Goal:** a professional suite.

**Requirements:**
- Override `get_settings` in tests with a test secret key and `access_token_minutes=1`.
- An expired-token test without `sleep`.
- A request-ID test: send `X-Request-ID: abc`, get it back. Send none, get a 32-character hex one.
- Make the whole suite run in under 5 seconds. Write `--durations=5` output before/after in a comment if you sped it up.

<details><summary>Hint 1</summary>`create_access_token` can take an optional `minutes` parameter, used only by the test.</details>
<details><summary>Hint 2</summary>`re.fullmatch(r"[0-9a-f]{32}", value)` checks the generated id.</details>
<details><summary>Hint 3</summary>If Argon2 is the slow part, override the hasher in tests with lower `time_cost`/`memory_cost` (see `help(pwdlib.hashers.argon2.Argon2Hasher)`).</details>

### Expert stretch goals (optional)
1. Rewrite the `engine` fixture as session-scoped, with a per-test transaction that rolls back. Compare timings.
2. An OpenAPI snapshot test: store `app.openapi()` as JSON once, fail if it changes unexpectedly.
3. Run the suite with `pytest -n auto` (`uv add --dev pytest-xdist`). Does anything break? Why?

---

## Self-check (tick honestly before saying "done")
- [ ] I can explain unit vs integration tests.
- [ ] I can write the client + database fixture chain **without looking at this page**.
- [ ] I can override dependencies and always clean up the overrides.
- [ ] I know why in-memory SQLite needs `StaticPool`, and that `ASGITransport` skips the lifespan.
- [ ] I can read a coverage report and add tests for missing lines.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 42: Active recall day](day-42-active-recall.md)
