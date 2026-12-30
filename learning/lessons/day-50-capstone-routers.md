# Day 50: Capstone: Routers and Exception Handlers

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2 (wiring and routers), Drill 1 |
| 2 | Level 3 and 4 (error handling and docs), Drills 2 and 3 |

**Today you will:**
- Connect HTTP to the services with thin routers and `Depends` wiring.
- Map every domain error to the right status code, in one place.
- Make the generated OpenAPI docs accurate and pleasant to use.

> Build day: try every step from memory first.

---

## Warm-up (5 min, from Days 01–49, answer before opening)
1. How do you register a handler for a custom exception class in FastAPI (Day 36)?
2. What does `response_model` do, and what's the modern alternative?
3. What does `APIRouter(prefix="/tasks", tags=["tasks"])` give you?
4. Which status code for: create, delete with no body, validation error?
5. How do you build a dependency that itself has dependencies?

<details><summary>Answers</summary>

1. `@app.exception_handler(MyError)` on an `async def handler(request, exc) -> JSONResponse`.
2. Filters and documents the output. Modern: just the return type annotation (`-> TaskOut`).
3. All routes start with `/tasks` and are grouped under "tasks" in `/docs`.
4. 201, 204, 422.
5. Give its function parameters with `Depends(...)` (or `Annotated` aliases). FastAPI builds the whole tree.
</details>

---

## Level 1: Beginner: wiring in `deps.py`

```
get_session ──► SqlTaskRepo(session) ──► TaskService(repo, publisher, committer) ──► endpoint
get_current_user (token → user)  ─────────────────────────────────────────────────► endpoint
```
```python
async def get_task_service(session: SessionDep) -> TaskService:
    return TaskService(SqlTaskRepo(session), DeliveryPublisher(session), session)

TaskServiceDep = Annotated[TaskService, Depends(get_task_service)]
CurrentUser = Annotated[User, Depends(get_current_user)]
```
FastAPI caches dependencies **within one request**: the session used by the repo and the publisher is the same object. That's what makes one request one transaction.

### Step 1: A thin router
```python
router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("", status_code=201)
async def create_task(data: TaskCreate, user: CurrentUser, service: TaskServiceDep) -> TaskOut:
    return await service.create(user.id, data)
```
✅ Every endpoint looks like this: 1–3 lines. No queries, no `if` rules.

### The endpoints
| Router | Endpoints |
|---|---|
| `auth.py` | `POST /auth/register` 201 · `POST /auth/token` · `GET /auth/me` |
| `tasks.py` | `POST /tasks` 201 · `GET /tasks` (filters) · `GET /tasks/{id}` · `PATCH /tasks/{id}` · `POST /tasks/{id}/complete` · `DELETE /tasks/{id}` 204 |
| `webhooks.py` | `POST /webhooks` 201 · `GET /webhooks` · `DELETE /webhooks/{id}` 204 · `GET /webhooks/{id}/deliveries` |

`main.py` does `app.include_router(...)` for each. Protect the task and webhook routers with `dependencies=[Depends(get_current_user)]` or a `CurrentUser` parameter.

---

## Level 2: Intermediate: one error format

### Map families, not every class
```python
@app.exception_handler(TaskHookError)
async def handle_domain_error(request: Request, exc: TaskHookError) -> JSONResponse:
    status = status_for(exc)          # your helper: the first family found in the class hierarchy
    return JSONResponse(status_code=status, content={"error": {"code": exc.code, "message": str(exc)}})
```
`STATUS_BY_FAMILY = {NotFound: 404, Conflict: 409, AuthError: 401}`, default 400. Walk `type(exc).__mro__` (the class and its parents, in order)
and take the first one found in the dict. New errors get the right code automatically.

### Make validation errors look the same
FastAPI's 422 body is `{"detail": [...]}`. To keep one format, add a handler for `RequestValidationError` that returns
`{"error": {"code": "validation_error", "message": "...", "details": exc.errors()}}`. (Optional, but write the decision down.)

### 401 needs a header
`AuthError` responses add `headers={"WWW-Authenticate": "Bearer"}`.

---

## Level 3: Advanced: accurate docs

- **Document errors** per route: `responses={404: {"model": ErrorOut, "description": "Task not found"}}`. `ErrorOut` is a schema of your error shape.
- **Summaries and descriptions:** the docstring of the endpoint becomes its description in `/docs`.
- **Examples:** `model_config = ConfigDict(json_schema_extra={"examples": [{...}]})` on input schemas.
- **Operation ids:** `generate_unique_id_function` on the app gives clean names for client generators.
- **204 responses:** `status_code=204` and return `None`; FastAPI sends no body.
- Check `/docs` and `/openapi.json`: every route, schema and error appears.

---

## Level 4: Expert: notes
- **Thin routers are a test signal:** if a router needs many tests of its own, logic is leaking into it.
- **Never leak internals in errors:** no stack traces, SQL or file paths in responses. Log them with the request ID; return a generic 500.
- **A catch-all handler** for `Exception` returning `{"error": {"code": "internal_error"}}` + `logger.exception(...)`. Keep the request ID in the body so users can report it.
- **Versioning:** `/v1/...` prefix (`APIRouter(prefix="/v1")` around all routers) costs nothing now and saves pain later.
- **Consistency beats cleverness:** same pagination parameters, same error shape, same naming everywhere.

---

## Pitfalls
- **Business logic in routers** ("if task.status == done: raise HTTPException") → duplicated, untested rules.
- **Handlers registered per class, one forgotten** → a 500 for a normal error. Map the families.
- **Different sessions in repo and publisher** → two transactions; events for rolled-back changes.
- **Returning ORM objects without a schema type** → fields leak (like hashed passwords).
- **`DELETE` returning a body with 204** → protocol error in some clients.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Wiring | `async def get_x_service(session: SessionDep) -> XService` · `XServiceDep = Annotated[XService, Depends(...)]` |
| Router | `APIRouter(prefix=..., tags=[...])` · `app.include_router(r)` |
| Endpoint | parse → one service call → return schema |
| Handler | `@app.exception_handler(TaskHookError)` · walk `type(exc).__mro__` · `JSONResponse(...)` |
| Docs | `responses={404: {"model": ErrorOut}}` · docstrings · examples |
| Codes | 201 create · 204 delete · 401 + header · 404 · 409 · 422 |

---

## REPL explorations
1. `TaskNotFound.__mro__`: what's in it, in which order?
2. With two dependencies both asking for `get_session`, how many sessions are created per request? (Add a `print` in `get_session`.)
3. Raise a plain `ValueError` in an endpoint. What does the client get, and what's in the server log?
4. `app.routes`: how many are there, and which ones did FastAPI add itself?
5. What does `/openapi.json` show under `components.schemas`?

<details><summary>Answers</summary>

1. `(TaskNotFound, NotFound, TaskHookError, Exception, BaseException, object)`.
2. One: dependencies are cached per request (unless `use_cache=False`).
3. `500 Internal Server Error` (plain text by default) and a traceback in the log.
4. Yours plus `/openapi.json`, `/docs`, `/docs/oauth2-redirect`, `/redoc`.
5. Every Pydantic model used in requests or responses, plus validation error schemas.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/capstone/src/taskhook/`.

### Drill 1: Beginner: `deps.py` and `routers/tasks.py`
- Session, current-user and service dependencies as `Annotated` aliases.
- All task endpoints, each 1–3 lines. Try them in `/docs` after logging in (Day 51 adds real tokens; for now, a temporary fake current user is fine).

<details><summary>Hint 1</summary>A temporary `get_current_user` that returns the first user in the database lets you test before Day 51. Mark it with a `# TODO day 51`.</details>
<details><summary>Hint 2</summary>`filters: Annotated[TaskFilters, Query()]` for the list endpoint.</details>
<details><summary>Hint 3</summary>`POST /tasks/{task_id}/complete` returns the updated `TaskOut`.</details>

### Drill 2: Intermediate: error handling in `main.py`
- The family-based domain error handler, the 401 header, a validation error handler with your error shape, a catch-all 500 handler with the request ID.
- `schemas.ErrorOut`, used in `responses=` for the main error codes on each route.

<details><summary>Hint 1</summary>`next((STATUS[c] for c in type(exc).__mro__ if c in STATUS), 400)`: think about why this works before using it.</details>
<details><summary>Hint 2</summary>`from fastapi.exceptions import RequestValidationError`.</details>
<details><summary>Hint 3</summary>`jsonable_encoder(exc.errors())` makes the details JSON-safe.</details>

### Drill 3: Advanced: `routers/auth.py`, `routers/webhooks.py`, docs polish
- The remaining routers. A `/v1` prefix for everything except `/health`.
- Docstrings and examples so `/docs` is self-explanatory. Every route lists its error responses.
- A quick test with `TestClient` per router to prove routes are registered (full tests on Day 52).

<details><summary>Hint 1</summary>A parent `api = APIRouter(prefix="/v1")`, `api.include_router(tasks.router)`, then `app.include_router(api)`.</details>
<details><summary>Hint 2</summary>`WebhookCreated` (with the secret) only for the POST response.</details>
<details><summary>Hint 3</summary>`tokenUrl` in `OAuth2PasswordBearer` must include the `/v1` prefix.</details>

### Expert stretch goals (optional)
1. Generate a typed Python client from `/openapi.json` with `uvx openapi-python-client generate --url ...` and use it in a script.
2. Add ETags to `GET /tasks/{id}` and support `If-None-Match` → 304.
3. Add rate limiting on `/auth/token` with a simple in-memory sliding window (Day 56 kata thinking).

---

## Self-check (tick honestly before saying "done")
- [ ] Every router endpoint is 1–3 lines.
- [ ] I can wire a service through `Depends` **without looking at this page**.
- [ ] All domain errors map to status codes in one handler, with one error shape.
- [ ] `/docs` shows all routes, schemas and error responses.
- [ ] `pytest`, `ruff`, `mypy` are green.
- [ ] Drill 1 done. (Drills 2–3 are a bonus, but needed for Day 51.)

**Next:** [Day 51: Capstone: JWT auth and outbound webhooks](day-51-capstone-auth-webhooks.md)
