# Day 35: FastAPI Fundamentals & Automatic API Docs

**Time:** 3 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up and Level 1 |
| 2 | Level 2 and Drill 1 |
| 3 | Level 3, then Drill 2 if time allows |

**Today you will:**
- Build a web API where type hints and Pydantic models do the validation for you.
- Write create/read/update/delete (CRUD) endpoints with correct status codes.
- Try every endpoint in the browser through the automatic `/docs` page.

From today until Day 45 you build **one** service step by step: `practice/docs_api/`, an API for workspaces and documents.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Setup (once)
```powershell
uv add "fastapi[standard]"
```
This installs FastAPI, the `uvicorn` server and the `fastapi` command.

---

## Warm-up (5 min, from Days 01–34, answer before opening)
1. Which Pydantic method gives a dict from a model? Which one validates a dict?
2. What do status codes 201, 204, 404 and 422 mean?
3. What does a decorator like `@app.command()` do with the function below it (Day 14, Day 27)?
4. What does `async def` + `await` let a server do while one request waits?
5. What's a Typer `Annotated[int, typer.Option(min=1)]` doing?

<details><summary>Answers</summary>

1. `model_dump()`. `Model.model_validate(data)`.
2. Created, No Content, Not Found, Unprocessable (invalid data).
3. Registers it (and may wrap it), so the framework can call it later.
4. Serve other requests on the same thread.
5. Adding CLI information and a minimum check to an `int` parameter.
</details>

---

## Level 1: Beginner: your first API

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **API** | A program other programs talk to, here over HTTP with JSON. |
| **Endpoint / route** | One URL + method the API answers: `GET /documents/7`. |
| **Path parameter** | A part of the URL path: the `7` in `/documents/7`. |
| **Query parameter** | After `?`: `/documents?tag=work&limit=10`. |
| **Request body** | JSON data sent with `POST` / `PUT` / `PATCH`. |
| **ASGI server** | The program that receives HTTP and calls your app: `uvicorn`. |
| **OpenAPI** | A standard description of an API. FastAPI generates it, and `/docs` shows it as a web page. |

### Step 1: Hello API
`practice/docs_api/app/__init__.py` (empty) and `practice/docs_api/app/main.py`:
```python
from fastapi import FastAPI

app = FastAPI(title="Docs API")

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
```
Run it:
```powershell
cd practice/docs_api
uv run fastapi dev app/main.py
```
✅ The terminal shows `Uvicorn running on http://127.0.0.1:8000`. It reloads automatically when you save a file.

| Open in the browser | You should see |
|---|---|
| `http://127.0.0.1:8000/health` | `{"status":"ok"}` |
| `http://127.0.0.1:8000/docs` | an interactive page listing `GET /health`. Click it → **Try it out** → **Execute** |
| `http://127.0.0.1:8000/openapi.json` | the raw API description |

> 🧠 `@app.get("/health")` registers the function for `GET` requests to `/health`. The return value becomes JSON.

### Step 2: Path and query parameters
```python
@app.get("/hello/{name}")
def hello(name: str, times: int = 1, loud: bool = False) -> dict[str, str]:
    text = " ".join([f"Hello {name}"] * times)
    return {"message": text.upper() if loud else text}
```
| Open | You should see |
|---|---|
| `/hello/Ada` | `{"message":"Hello Ada"}` |
| `/hello/Ada?times=2&loud=true` | `{"message":"HELLO ADA HELLO ADA"}` |
| `/hello/Ada?times=two` | status **422** with a JSON error: `"Input should be a valid integer..."` |

The rule: a name in `{...}` in the path → **path** parameter. Any other simple parameter → **query** parameter.
The type hints convert and check, exactly like Typer (Day 27) and Pydantic (Day 23).

### Step 3: A request body
```python
from pydantic import BaseModel, Field

class DocumentIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    body: str = ""
    tags: list[str] = []

@app.post("/documents")
def create_document(doc: DocumentIn) -> DocumentIn:
    return doc
```
A parameter typed as a **Pydantic model** → read from the **JSON body**. Try it in `/docs`: send `{"title": ""}` and see the 422.

---

## Level 2: Intermediate: CRUD with proper responses

### Separate input and output models
```python
class DocumentIn(BaseModel):            # what clients send
    title: str = Field(min_length=1, max_length=200)
    body: str = ""
    tags: list[str] = []

class DocumentOut(DocumentIn):          # what the API returns
    id: int
    created_at: datetime
```
Clients never send `id` or `created_at`. The server decides them.

### The CRUD endpoints (in-memory for today)
```python
from fastapi import HTTPException, status

documents: dict[int, DocumentOut] = {}

@app.post("/documents", status_code=status.HTTP_201_CREATED)
def create_document(doc: DocumentIn) -> DocumentOut: ...

@app.get("/documents")
def list_documents(tag: str | None = None, limit: int = 20, offset: int = 0) -> list[DocumentOut]: ...

@app.get("/documents/{doc_id}")
def get_document(doc_id: int) -> DocumentOut:
    if doc_id not in documents:
        raise HTTPException(status_code=404, detail="Document not found")
    return documents[doc_id]

@app.put("/documents/{doc_id}")
def replace_document(doc_id: int, doc: DocumentIn) -> DocumentOut: ...

@app.delete("/documents/{doc_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(doc_id: int) -> None: ...
```
| Method + path | Meaning | Success status |
|---|---|---|
| `POST /documents` | create | 201 Created |
| `GET /documents` | list (with filters) | 200 |
| `GET /documents/{id}` | read one | 200 (404 if missing) |
| `PUT /documents/{id}` | replace all fields | 200 |
| `PATCH /documents/{id}` | change some fields | 200 |
| `DELETE /documents/{id}` | delete | 204 No Content (no body) |

- `raise HTTPException(404, detail=...)` stops the request and sends `{"detail": "Document not found"}`.
- `status.HTTP_201_CREATED` is just `201` with a readable name.

### Return types filter the output
The return type annotation (`-> DocumentOut`) is also the **response model**: FastAPI validates what you return and
**drops** fields that aren't in the model. That's how you avoid leaking a `password_hash` by accident.

### Constraints on path and query parameters
```python
from typing import Annotated
from fastapi import Path, Query

@app.get("/documents")
def list_documents(
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[DocumentOut]: ...
```
Same `Annotated` style as Typer.

---

## Level 3: Advanced: PATCH, errors and structure

### PATCH: only change what was sent
```python
class DocumentPatch(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    body: str | None = None
    tags: list[str] | None = None

@app.patch("/documents/{doc_id}")
def update_document(doc_id: int, patch: DocumentPatch) -> DocumentOut:
    current = ...  # 404 if missing
    changes = patch.model_dump(exclude_unset=True)
    updated = current.model_copy(update=changes)
    ...
```
`exclude_unset=True` keeps only the fields the client **actually sent**. A field sent as `null` is different from a field not sent.

### Custom exception handlers
Domain code shouldn't know about HTTP. Raise your own exceptions, and map them to responses in one place:
```python
from fastapi import Request
from fastapi.responses import JSONResponse

class DocumentNotFound(Exception):
    def __init__(self, doc_id: int) -> None:
        self.doc_id = doc_id

@app.exception_handler(DocumentNotFound)
async def not_found_handler(request: Request, exc: DocumentNotFound) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": f"Document {exc.doc_id} not found"})
```

### `async def` or `def` for endpoints?
| Write | When | FastAPI runs it |
|---|---|---|
| `async def` | the body only awaits async things (async DB, `AsyncClient`) | on the event loop |
| `def` | the body calls blocking code | in a thread pool, automatically |

Never call blocking code inside an `async def` endpoint (Day 32): it freezes every request.

### Files for today
```
practice/docs_api/
    app/
        __init__.py
        main.py          ← the FastAPI app and routes
        schemas.py       ← DocumentIn, DocumentOut, DocumentPatch
        errors.py        ← domain exceptions + handlers
```

---

## Level 4: Expert: professional notes
- **How it works:** FastAPI is built on Starlette (the web toolkit) and Pydantic (validation). Uvicorn is the ASGI server.
- **`fastapi dev` vs `fastapi run`:** `dev` reloads on change and listens only on localhost. `run` is for production (Day 45).
- **Status codes matter to clients.** 400 vs 422 vs 409 (conflict, e.g. a duplicate title) tell the client what to fix.
- **Pagination:** `limit` + `offset` is simple. For large or changing data, cursor pagination (`?after=<id>`) is more stable.
- **`response_model_exclude_none=True`** on a route drops `null` fields from the output.
- **`tags=["documents"]`** on routes groups them in `/docs`. **`summary`** and docstrings become their descriptions.
- **Routers** (`APIRouter`) split a big app into files. You'll use them in the capstone (Day 50).
- **The OpenAPI schema** can generate client code in other languages for your API.

---

## Pitfalls
- **Path parameter type mismatch:** `/documents/abc` with `doc_id: int` → 422, not 404. That's correct behaviour.
- **Route order:** `/documents/{doc_id}` declared before `/documents/search` makes `search` try to parse as an id. Declare fixed paths first.
- **Returning a dict with extra keys** when the return type is a model: extra keys are dropped silently. Good for safety, surprising when debugging.
- **A body for `DELETE` with 204**: a 204 response must not have a body. Return `None`.
- **In-memory storage resets** on every reload. Day 37 adds a real database.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| App | `app = FastAPI(title=...)` · run: `uv run fastapi dev app/main.py` · docs at `/docs` |
| Routes | `@app.get` `@app.post` `@app.put` `@app.patch` `@app.delete` |
| Inputs | `{name}` in path → path param · simple param → query · Pydantic model → JSON body |
| Constraints | `Annotated[int, Query(ge=1, le=100)]` · `Path(ge=1)` |
| Output | return type = response model (filters fields) · `status_code=201` on the decorator |
| Errors | `raise HTTPException(status_code=404, detail="...")` · `@app.exception_handler(MyError)` |
| PATCH | `patch.model_dump(exclude_unset=True)` → `model_copy(update=...)` |
| sync/async | `async def` only with awaits · `def` for blocking code |

---

## REPL explorations (use `/docs`, the browser and `help`)
1. In `/docs`, open the **Schemas** section at the bottom. Which models are there?
2. Send `POST /documents` with `{"title": "a", "extra": 1}`. What happens to `extra`?
3. What does a 422 response body look like for a missing `title`?
4. What does `/redoc` show?
5. What status does `GET /documents/0` give if you never created document 0?

<details><summary>Answers</summary>

1. `DocumentIn`, `DocumentOut`, `DocumentPatch`, plus `HTTPValidationError` and `ValidationError`.
2. Ignored (Pydantic's default). Add `extra="forbid"` to make it a 422.
3. `{"detail": [{"type": "missing", "loc": ["body", "title"], "msg": "Field required", ...}]}`
4. Another documentation page, generated from the same OpenAPI description.
5. 404 with your `detail` message.
</details>

---

## Drills (write every line yourself, no copy-paste)

Everything goes in `practice/docs_api/app/`. All the logic is yours.

### Drill 1: Beginner: `main.py` with health and hello
**Goal:** a running API you can explore.

1. `GET /health` → `{"status": "ok", "version": "0.1.0"}`.
2. `GET /hello/{name}` with `times` (1–5) and `loud` query parameters.
3. `GET /convert?value=10&source=km&target=mi` using your Day 27 unit logic (a `StrEnum` query parameter).
4. Try every endpoint in `/docs`, including invalid input. Write down 3 different error responses you saw, in a comment.

<details><summary>Hint 1</summary>A `StrEnum` as a query parameter type gives a dropdown in `/docs`.</details>
<details><summary>Hint 2</summary>`Annotated[int, Query(ge=1, le=5)] = 1`.</details>
<details><summary>Hint 3</summary>For impossible conversions, raise `HTTPException(400, detail=...)`.</details>

### Drill 2: Intermediate: `schemas.py` + documents CRUD in `main.py`
**Goal:** the full documents API, in memory.

1. `DocumentIn`, `DocumentOut` (with `id`, `created_at`, `updated_at`), `DocumentPatch`.
2. All six endpoints from Level 2 (including `PATCH`). Ids increase from 1.
3. `GET /documents` filters by `tag` and by a `q` search in title and body (case-insensitive), with `limit`/`offset`.
4. Creating a document with a title that already exists → **409 Conflict**.
5. Run through a full life cycle in `/docs`: create 3, list, filter, patch one, delete one, get the deleted one (404).

<details><summary>Hint 1</summary>A module-level counter with `itertools.count(1)` (Day 12) gives the next id.</details>
<details><summary>Hint 2</summary>Use `datetime.now(UTC)` for the times.</details>
<details><summary>Hint 3</summary>Compare titles in lower case for the conflict check.</details>

### Drill 3: Advanced: `errors.py` + a cleaner structure
**Goal:** keep HTTP out of your logic.

1. Move the storage logic into a small `DocumentStore` class (plain Python, no FastAPI imports) in `app/store.py`, raising
   `DocumentNotFound` and `DuplicateTitle`.
2. `errors.py` registers exception handlers that turn them into 404 and 409 responses with consistent JSON:
   `{"error": "document_not_found", "detail": "..."}`.
3. Add `tags=["documents"]`, summaries and docstrings, so `/docs` looks professional.
4. Write `practice/docs_api/requests.http` (or a short script with `httpx`) that exercises every endpoint.

<details><summary>Hint 1</summary>`main.py` creates one `DocumentStore()` and the routes call it.</details>
<details><summary>Hint 2</summary>A function `register_error_handlers(app: FastAPI) -> None` in `errors.py`, called once from `main.py`.</details>
<details><summary>Hint 3</summary>The VS Code "REST Client" extension runs `.http` files. A script with `httpx.Client(base_url="http://127.0.0.1:8000")` also works.</details>

### Expert stretch goals (optional)
1. Add `GET /documents/{id}/stats` returning word count, line count and reading time.
2. Add cursor pagination: `?after=<id>&limit=10`, returning `next_cursor`.
3. Add `extra="forbid"` to the input models and see the new 422 errors.

---

## Self-check (tick honestly before saying "done")
- [ ] I can start a FastAPI app and find `/docs` **without looking at this page**.
- [ ] I know which parameters become path, query or body.
- [ ] I can write CRUD endpoints with the right status codes and 404s.
- [ ] I use separate input and output models.
- [ ] I know when an endpoint should be `async def` and when `def`.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 36: Dependency injection with Depends](day-36-fastapi-depends.md)
