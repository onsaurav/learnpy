# Day 36: Dependency Injection in FastAPI (`Depends`)

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2, Drill 1 |
| 2 | Level 3, Drill 2, then Drill 3 if time allows |

**Today you will:**
- Let FastAPI give each endpoint what it needs: settings, a store, pagination, the current user.
- Chain dependencies, and clean up after a request with `yield`.
- Swap any dependency in tests with one line.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–35, answer before opening)
1. What is dependency injection, in one sentence (Day 21)?
2. What does `@cache def get_settings()` give you (Day 26)?
3. What does a pytest fixture with `yield` do (Day 25)?
4. Which status code means "not logged in"? And "logged in, but not allowed"?
5. Which FastAPI parameter type is read from the JSON body?

<details><summary>Answers</summary>

1. Give an object or function the helpers it needs from outside, instead of creating them inside.
2. The same `Settings` object on every call, created once.
3. Prepares a value, gives it to the test, then runs cleanup code.
4. 401 Unauthorized. 403 Forbidden.
5. A Pydantic model.
</details>

---

## Level 1: Beginner: your first dependency

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Dependency** | Something an endpoint needs that FastAPI provides: a value, an object, a check. |
| **`Depends`** | Marks a parameter as "call this function and give me its result". |
| **Dependency chain** | A dependency that itself has dependencies. FastAPI resolves them all. |
| **Override** | Replacing a dependency with another one, mostly in tests. |

### Step 1: Shared query parameters
Many list endpoints repeat `limit` and `offset`. Put them in one function:
```python
from typing import Annotated
from fastapi import Depends, Query

class Page:
    def __init__(self, limit: int, offset: int) -> None:
        self.limit, self.offset = limit, offset

def pagination(
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> Page:
    return Page(limit, offset)

@app.get("/documents")
def list_documents(page: Annotated[Page, Depends(pagination)]) -> list[DocumentOut]:
    ...
```
For every request, FastAPI:
1. sees `Depends(pagination)`,
2. reads `limit` and `offset` from the query string for `pagination`, validating them,
3. calls `pagination(...)` and passes the result as `page`.

✅ In `/docs`, `GET /documents` still shows `limit` and `offset`: dependencies' parameters become the endpoint's parameters.

### Step 2: A type alias keeps routes short
```python
PageDep = Annotated[Page, Depends(pagination)]

@app.get("/documents")
def list_documents(page: PageDep) -> list[DocumentOut]: ...
```
Every list endpoint now gets pagination with one parameter.

---

## Level 2: Intermediate: settings, stores and chains

### Settings as a dependency
```python
from functools import cache

@cache
def get_settings() -> Settings:          # Settings is your pydantic-settings class (Day 26)
    return Settings()

SettingsDep = Annotated[Settings, Depends(get_settings)]

@app.get("/health")
def health(settings: SettingsDep) -> dict[str, str]:
    return {"status": "ok", "env": settings.environment}
```

### The store as a dependency
```python
_store = DocumentStore()

def get_store() -> DocumentStore:
    return _store

StoreDep = Annotated[DocumentStore, Depends(get_store)]

@app.get("/documents/{doc_id}")
def get_document(doc_id: int, store: StoreDep) -> DocumentOut:
    return store.get(doc_id)
```
Routes no longer touch module-level variables directly. That one indirection is what makes testing easy (Level 3).

### `yield` dependencies: setup and cleanup per request
```python
from collections.abc import Iterator

def get_db() -> Iterator[Connection]:
    con = connect()
    try:
        yield con           # the endpoint runs here
    finally:
        con.close()         # after the response is ready, even on errors
```
Same shape as `@contextmanager` (Day 13) and pytest fixtures (Day 25). On Day 37 this gives each request its own database session.

### Chains: dependencies that depend on others
```python
from fastapi import Header, HTTPException

def get_current_user(
    x_user: Annotated[str | None, Header()] = None,     # reads the "X-User" header
    store: StoreDep = ...,
) -> User:
    if x_user is None:
        raise HTTPException(status_code=401, detail="Missing X-User header")
    ...
    return user

UserDep = Annotated[User, Depends(get_current_user)]

@app.post("/documents", status_code=201)
def create_document(doc: DocumentIn, user: UserDep, store: StoreDep) -> DocumentOut: ...
```
- `Header()` reads a request header. `x_user` matches the header `X-User` (underscores become dashes).
- FastAPI builds the whole graph: `get_settings` → `get_store` → `get_current_user` → the endpoint.
- **Each dependency runs once per request**, even if several parameters use it. The result is cached for that request.
- A dependency raising `HTTPException` stops the request before the endpoint runs: perfect for auth checks.

> 🧠 Today `X-User: ada` is a fake login, just to learn the pattern. Day 40 replaces it with real tokens.

---

## Level 3: Advanced: testing with overrides

### `TestClient`
```python
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
```
`TestClient` calls your app **in the same process**, no server needed. It uses httpx under the hood (Day 28).

### Swapping a dependency
```python
def test_create_document_uses_fake_store() -> None:
    fake = DocumentStore()
    app.dependency_overrides[get_store] = lambda: fake
    try:
        response = client.post("/documents", json={"title": "Hi"}, headers={"X-User": "ada"})
        assert response.status_code == 201
        assert fake.count() == 1
    finally:
        app.dependency_overrides.clear()
```
`app.dependency_overrides[original] = replacement` makes **every** use of `original` call the replacement instead.
Settings, stores, the current user, the database: any of them can be replaced for a test.

### A fixture that does it cleanly
```python
@pytest.fixture
def client() -> Iterator[TestClient]:
    app.dependency_overrides[get_store] = DocumentStore      # a fresh store per test
    app.dependency_overrides[get_settings] = lambda: Settings(environment="test", api_key="x")
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
```

### Dependencies on the router or app
`@app.get("/admin/stats", dependencies=[Depends(require_admin)])` runs a check without passing a value to the endpoint.
`FastAPI(dependencies=[...])` applies to every route.

---

## Level 4: Expert: professional notes
- **Classes as dependencies:** `Depends(Page)` works with a class: its `__init__` parameters become query parameters.
- **Async dependencies** (`async def get_db()`) are awaited. Use them for async resources (Day 39).
- **`yield` dependency cleanup** runs after the response is generated. If cleanup can fail, keep it small and safe.
- **Per-request cache:** if two dependencies both need `get_db`, they get the **same** connection within one request. `Depends(get_db, use_cache=False)` opts out.
- **Lifespan:** for things that live for the whole app (an `AsyncClient`, a connection pool), use the app's `lifespan` function, and expose them through dependencies (Day 39, Day 43).
- **Don't hide business logic in dependencies.** They provide things and check access; the domain service does the work.
- **The DI graph is visible in `/docs`**: every query parameter or header that a dependency needs appears on the route.

---

## Pitfalls
- **`Depends(get_store())`** (with brackets) calls it once at import. Write `Depends(get_store)`.
- **Forgetting `app.dependency_overrides.clear()`** → overrides leak into the next tests.
- **Overriding a different function object** than the one used in `Depends(...)` → the override is ignored. Import the same function.
- **Module-level state shared by all tests** → order-dependent tests. Give each test a fresh store via an override.
- **Header names:** `x_user` reads `X-User`. A header with underscores in its real name needs `Header(convert_underscores=False)`.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Use | `param: Annotated[T, Depends(func)]` · alias `TDep = Annotated[T, Depends(func)]` |
| Provide | `def get_store() -> Store: return _store` |
| Cleanup | `def get_db() -> Iterator[Con]: con = ...; try: yield con finally: con.close()` |
| Chains | a dependency can take `Depends(...)` parameters too · runs once per request |
| Headers | `x_user: Annotated[str \| None, Header()] = None` |
| Guard | raise `HTTPException(401/403)` inside a dependency |
| Test | `TestClient(app)` · `app.dependency_overrides[get_x] = fake` · `.clear()` |

---

## REPL explorations (use `/docs`, `help` and tests)
1. After adding `PageDep`, do `limit` and `offset` still appear in `/docs`?
2. Put a `print` in `get_settings` (without `@cache`). How often does it run per request? With `@cache`?
3. Use `get_store` in two dependencies of one endpoint, with a `print`. How often does it run?
4. What does `app.dependency_overrides` look like before and after setting an override?
5. What status do you get without the `X-User` header?

<details><summary>Answers</summary>

1. Yes, as query parameters of the route.
2. Once per request without `@cache` (and once per app with it).
3. Once: results are cached per request.
4. An empty dict, then `{<function get_store ...>: <function <lambda> ...>}`.
5. 401 with your `detail` message.
</details>

---

## Drills (write every line yourself, no copy-paste)

Everything goes in `practice/docs_api/`. All the logic is yours.

### Drill 1: Beginner: `app/deps.py` with pagination and settings
**Goal:** move repeated parameters into dependencies.

1. `app/settings.py`: a `Settings` class (prefix `DOCS_`) with `environment` (`"dev"`/`"test"`/`"prod"`), `max_page_size` (default 100) and `api_title`.
2. `app/deps.py`: `get_settings` (cached), `pagination` (using `max_page_size` from settings, so it's a chain!), and the type aliases.
3. Use them in `main.py`. `/health` shows the environment.

<details><summary>Hint 1</summary>`pagination` can take `settings: SettingsDep` as a parameter, then check `limit` against `settings.max_page_size`.</details>
<details><summary>Hint 2</summary>Raise `HTTPException(422, ...)` when `limit` is too big.</details>
<details><summary>Hint 3</summary>Set `DOCS_ENVIRONMENT=prod` in PowerShell (`$env:DOCS_ENVIRONMENT="prod"`) and restart to see it change.</details>

### Drill 2: Intermediate: the store and a fake current user
**Goal:** a dependency chain with an auth check.

1. `get_store` dependency for your Day 35 `DocumentStore`.
2. A `User` model (`username`, `is_admin`), and a hard-coded dict of 3 users in `deps.py` for now.
3. `get_current_user` reads `X-User`: missing → 401, unknown → 401.
4. Documents get an `owner` field. Only the owner can `PATCH`/`DELETE` (others → 403). Everyone can read.
5. `GET /admin/stats` (number of documents per owner) is only for admins: use `dependencies=[Depends(require_admin)]`.

<details><summary>Hint 1</summary>`require_admin(user: UserDep) -> None` raises 403 if `not user.is_admin`.</details>
<details><summary>Hint 2</summary>The ownership check belongs in the route or the store, not in a dependency: it needs the document.</details>
<details><summary>Hint 3</summary>`collections.Counter(doc.owner for doc in ...)` for the stats.</details>

### Drill 3: Advanced: `conftest.py` + `tests/test_api.py`
**Goal:** test the API with overrides.

1. `practice/docs_api/conftest.py` (so tests can `import app`) and a `client` fixture with a fresh store and test settings per test.
2. Tests: health shows `"test"`; create → 201; missing header → 401; unknown user → 401; a non-owner delete → 403;
   owner delete → 204 then get → 404; admin stats with and without admin; pagination over the limit → 422.
3. Override `get_current_user` directly in one test to skip the header completely.

Run with `uv run pytest practice/docs_api -v`.

<details><summary>Hint 1</summary>`app.dependency_overrides[get_store] = DocumentStore` works because the class itself is a function returning a new store.</details>
<details><summary>Hint 2</summary>A small helper `def as_user(name): return {"X-User": name}` keeps tests readable.</details>
<details><summary>Hint 3</summary>Use `with TestClient(app) as c:` inside the fixture, so the app's startup/shutdown runs too.</details>

### Expert stretch goals (optional)
1. Make `pagination` a class dependency: `Depends(Page)` with a classmethod-free `__init__`.
2. Add a `yield` dependency that measures and logs the time of each request (Day 26 logging).
3. Parametrize the permission tests: (user, method, expected status) for every combination.

---

## Self-check (tick honestly before saying "done")
- [ ] I can write a dependency and use it with `Annotated[..., Depends(...)]` **without looking at this page**.
- [ ] I can chain dependencies and explain that each runs once per request.
- [ ] I can write a `yield` dependency with cleanup.
- [ ] I can stop a request with 401/403 from a dependency.
- [ ] I can override dependencies in tests and clean up afterwards.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 37: SQLAlchemy 2.0 ORM](day-37-sqlalchemy.md)
