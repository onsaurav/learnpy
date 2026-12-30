# Day 40: Authentication, Password Hashing and Middleware

**Time:** 3 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 (hashing), Drill 1 |
| 2 | Level 2 (tokens and protected routes), Drill 2 |
| 3 | Level 3 and 4 (middleware), Drill 3 |

**Today you will:**
- Store passwords safely, so that a database leak doesn't leak passwords.
- Log users in and give them a signed token (JWT).
- Protect routes, and add a middleware that tags every request with an ID.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Setup (once)
```powershell
uv add "pwdlib[argon2]" pyjwt
```
- **pwdlib**: password hashing. `[argon2]` adds the Argon2 algorithm, the current recommendation.
- **PyJWT** (imported as `jwt`): creates and checks JSON Web Tokens.

---

## Warm-up (5 min, from Days 01–39, answer before opening)
1. What does a `yield` dependency do after the `yield`?
2. How do you make a dependency apply to **every** route of a router (Day 36)?
3. Which status code means "who are you?" and which means "I know you, but no"?
4. Where do secrets like a signing key come from (Day 26)? Which type hides them in logs?
5. What does `secrets.token_urlsafe(32)` return?

<details><summary>Answers</summary>

1. Runs cleanup after the response is ready (closing a session, for example).
2. `APIRouter(dependencies=[Depends(...)])`.
3. 401 Unauthorized = not authenticated. 403 Forbidden = authenticated, but not allowed.
4. Settings / environment variables. `SecretStr` shows `**********`.
5. A random, URL-safe string (about 43 characters for 32 bytes). Good for keys and tokens.
</details>

---

## Level 1: Beginner: storing passwords

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Authentication** | Proving **who** you are (login). |
| **Authorisation** | Deciding **what** you may do (permissions). |
| **Hash** | A one-way scramble: easy to compute from the password, practically impossible to reverse. |
| **Salt** | Random data mixed into each hash, so two equal passwords get different hashes. |
| **Token** | A string the server gives you after login. You send it with each request instead of the password. |
| **JWT** | JSON Web Token: a token holding JSON data, **signed** so the server can tell if it was changed. |
| **Bearer token** | A token sent in the header `Authorization: Bearer <token>`. |
| **Middleware** | Code that runs around **every** request, before and after the endpoint. |

### Why never store the password itself
If the database leaks, every password leaks, and people reuse passwords. Instead, store a **slow, salted hash**.
At login, hash what the user typed and compare. Argon2 is designed to be slow on purpose, which makes guessing expensive.

### Step 1: Hash and verify in the REPL
```python
>>> from pwdlib import PasswordHash
>>> hasher = PasswordHash.recommended()
>>> h = hasher.hash("secret")
>>> h[:30]
'$argon2id$v=19$m=65536,t=3,p=4'
>>> hasher.verify("secret", h), hasher.verify("wrong", h)
(True, False)
```
✅ Hash `"secret"` twice: the two hashes are **different** (different salts), yet both verify. The hash string contains
the algorithm and its settings, so it can be checked later even if the defaults change.

### Step 2: A `User` model
Add to `app/models.py`: `id`, `email` (unique, indexed), `hashed_password`, `is_active` (default `True`), `created_at`.
Generate an Alembic migration (Day 38).

### Step 3: Register
`POST /auth/register` takes `email` and `password`, hashes the password and saves the user.
The response model (`UserOut`) has **no** password field, not even the hash.

---

## Level 2: Intermediate: tokens and protected routes

### How token login works
```
1. POST /auth/token   (form: username, password)
2. server: find user, verify password → create a JWT {"sub": "42", "exp": <in 30 min>} signed with SECRET_KEY
3. client keeps the token, sends   Authorization: Bearer eyJhbGciOi...
4. server: verify signature and expiry → user id 42 → load user → run endpoint
```

### Step 1: Create and read a token
```python
import jwt
from datetime import UTC, datetime, timedelta

payload = {"sub": str(user.id), "exp": datetime.now(UTC) + timedelta(minutes=30)}
token = jwt.encode(payload, secret_key, algorithm="HS256")
data = jwt.decode(token, secret_key, algorithms=["HS256"])
```
✅ (as in "you should see"), the errors you'll handle:
| Situation | Exception (all are subclasses of `jwt.InvalidTokenError`) |
|---|---|
| wrong key or changed token | `InvalidSignatureError: Signature verification failed` |
| `exp` in the past | `ExpiredSignatureError: Signature has expired` |
| `"sub": 42` (an int) | `InvalidSubjectError: Subject must be a string` |
| a short key like `"k"` | a warning: `InsecureKeyLengthWarning` (use at least 32 bytes) |

> 🧠 A JWT is **signed, not encrypted**. Anyone can read its contents (try pasting one into a base64 decoder). Never put secrets in it.

### Step 2: The login endpoint
FastAPI's standard login form:
```python
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

@router.post("/token")
async def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], ...) -> Token:
    ...   # form.username, form.password
```
`Token` is a Pydantic model: `access_token: str`, `token_type: str = "bearer"`. Wrong email **or** wrong password →
the **same** 401 message, so attackers can't find which emails exist.

### Step 3: The current user dependency
```python
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")

async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], session: SessionDep) -> User:
    ...   # decode, load user, raise 401 on any problem
CurrentUser = Annotated[User, Depends(get_current_user)]
```
`OAuth2PasswordBearer` reads the `Authorization` header. Without it, the response is automatically
`401 {"detail": "Not authenticated"}` with the header `WWW-Authenticate: Bearer`.

Bonus: in `/docs` an **Authorize** button appears. Log in there and Swagger sends the token for you.

### Step 4: Protect routes
Add `user: CurrentUser` to an endpoint, or `dependencies=[Depends(get_current_user)]` to a router.

---

## Level 3: Advanced: ownership and middleware

### Authorisation: whose data is it?
Give `Workspace` an `owner_id` foreign key. Every query filters by the current user:
`select(Workspace).where(Workspace.owner_id == user.id)`. Somebody else's workspace → **404**, not 403: don't reveal that it exists.

### Middleware: code around every request
```python
@app.middleware("http")
async def add_request_id(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex
    response = await call_next(request)            # runs the rest of the app
    response.headers["X-Request-ID"] = request_id
    return response
```
Code before `call_next` runs on the way **in**, code after on the way **out**. Good for: request IDs, timing, logging, security headers.

### Correlation IDs in logs with `contextvars`
A `ContextVar` holds a value per request (per task), even with many requests running at once:
```python
from contextvars import ContextVar
request_id_var: ContextVar[str] = ContextVar("request_id", default="-")
```
The middleware calls `request_id_var.set(...)`. A `logging.Filter` (Day 26) copies `request_id_var.get()` onto each
log record, and the format uses `%(request_id)s`. Now every log line of one request shares an ID.

### CORS (when a browser app on another domain calls your API)
```python
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["*"], allow_headers=["*"])
```

---

## Level 4: Expert: professional notes
- **Never write your own crypto.** Use Argon2 (pwdlib) for passwords and a maintained JWT library.
- **Always pass `algorithms=[...]` to `jwt.decode`.** Never accept the algorithm the token claims.
- **Short-lived access tokens** (15–60 min). Longer sessions use refresh tokens, stored and revocable on the server.
- **JWTs can't be revoked** before they expire, unless you keep a deny-list or a per-user "token version".
- **Timing:** `hasher.verify` takes the same time for right and wrong passwords. When the email doesn't exist, still run a
  dummy verify, so response time doesn't reveal which emails are registered.
- **Rate-limit** the login endpoint (outside today's scope: a reverse proxy or a library).
- **Middleware order:** the last one added runs first (outermost). Pure ASGI middleware is faster than `@app.middleware`, which is fine for most apps.
- `pwdlib` can **rehash**: `hasher.verify_and_update(password, hash)` returns a new hash when the settings have changed. Save it.

---

## Pitfalls
- **Returning the user model with `hashed_password`** → always use a response model without it.
- **`"sub": user.id`** (an int) → `InvalidSubjectError`. Use `str(user.id)` and `int(...)` when reading it back.
- **Naive datetimes for `exp`** → wrong expiry. Use `datetime.now(UTC)`.
- **Hard-coded `SECRET_KEY`** in code → leaked in git. Settings + `SecretStr` + `.env`.
- **Different error messages** for "no such user" and "wrong password" → user enumeration.
- **Catching only `ExpiredSignatureError`** → other bad tokens crash with a 500. Catch `jwt.InvalidTokenError`.
- **Forgetting the form data dependency:** `OAuth2PasswordRequestForm` needs `python-multipart` (included in `fastapi[standard]`).

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Hash | `hasher = PasswordHash.recommended()` · `hasher.hash(pw)` · `hasher.verify(pw, h)` |
| Token | `jwt.encode({"sub": str(id), "exp": ...}, key, algorithm="HS256")` · `jwt.decode(t, key, algorithms=["HS256"])` |
| Errors | `jwt.InvalidTokenError` (base) · `ExpiredSignatureError` · `InvalidSignatureError` |
| FastAPI | `OAuth2PasswordBearer(tokenUrl=...)` · `OAuth2PasswordRequestForm` · `CurrentUser = Annotated[User, Depends(get_current_user)]` |
| Codes | 401 + `WWW-Authenticate: Bearer` = who are you · 403 = not allowed · 404 for others' data |
| Middleware | `@app.middleware("http")` · `response = await call_next(request)` |
| Per-request value | `ContextVar("name", default=...)` · `.set()` · `.get()` |

---

## REPL explorations (use `dir()`, `help()`, experiments)
1. Split a JWT on `"."`. How many parts? Decode the middle one with `base64.urlsafe_b64decode` (add `"=="` padding).
2. What does `jwt.decode(token, options={"verify_signature": False})` do, and when is it **dangerous**?
3. `hasher.hash("x") == hasher.hash("x")`?
4. What does `dir(jwt)` show that ends in `Error`?
5. Send a request with `Authorization: Token abc` (not `Bearer`). What happens?

<details><summary>Answers</summary>

1. 3: header, payload, signature. The middle part is your JSON payload, readable by anyone.
2. Reads the payload without checking it. Dangerous for anything except debugging: a forged token would be accepted.
3. `False`: different salts.
4. `ExpiredSignatureError`, `InvalidTokenError`, `DecodeError`, `InvalidSignatureError`, `InvalidAudienceError` and more.
5. 401 "Not authenticated": `OAuth2PasswordBearer` only accepts the `Bearer` scheme.
</details>

---

## Drills (write every line yourself, no copy-paste)

Everything goes in `practice/docs_api/`. All the logic is yours.

### Drill 1: Beginner: users and password hashing
**Goal:** safe registration.
**File:** `app/security.py` (hash and verify helpers), the `User` model, `app/routers/auth.py` (create the `routers/` package).

**Requirements:**
- `hash_password(plain: str) -> str` and `verify_password(plain: str, hashed: str) -> bool`.
- `POST /auth/register`: email (Pydantic `EmailStr`, needs `uv add email-validator` if not present), password (min 8 characters).
- Duplicate email → 409. The response never includes the password or the hash.
- A migration for the `users` table.

<details><summary>Hint 1</summary>Create one module-level `PasswordHash.recommended()`; it's safe to reuse.</details>
<details><summary>Hint 2</summary>`Field(min_length=8)` on the password field of `UserCreate`.</details>
<details><summary>Hint 3</summary>The unique constraint on `email` plus catching `IntegrityError` (Day 37) gives you the 409.</details>

### Drill 2: Intermediate: login and protected routes
**Goal:** token auth across the API.

**Requirements:**
- `secret_key: SecretStr` and `access_token_minutes: int = 30` in `Settings`.
- `create_access_token(user_id: int) -> str` and `POST /auth/token` returning `Token`.
- `get_current_user` dependency: missing, invalid, expired token, unknown or inactive user → 401 with `WWW-Authenticate: Bearer`.
- `GET /auth/me` returns the current user. All `/workspaces` and `/documents` routes need login.
- Use the Authorize button in `/docs` to try it.

<details><summary>Hint 1</summary>`settings.secret_key.get_secret_value()` gives the real string.</details>
<details><summary>Hint 2</summary>One `HTTPException(401, "Could not validate credentials", headers={"WWW-Authenticate": "Bearer"})`, raised from every failure path.</details>
<details><summary>Hint 3</summary>`except jwt.InvalidTokenError` covers expired, changed and badly formed tokens.</details>

### Drill 3: Advanced: ownership, request IDs and tests
**Goal:** per-user data and traceable logs.

**Requirements:**
- `Workspace.owner_id`, with a migration. Users only see and change their own workspaces and documents (others → 404).
- A middleware that sets `X-Request-ID` (reuse the incoming one or create one) and logs `method path status duration_ms`.
- A `ContextVar` + logging filter so every log line during a request shows its request ID.
- `tests/test_auth.py`: register, login, wrong password, no token, expired token (create one with `exp` in the past), another user's workspace → 404.

<details><summary>Hint 1</summary>For timing: `time.perf_counter()` before and after `call_next`.</details>
<details><summary>Hint 2</summary>A filter is a class with `filter(self, record) -> bool` that sets `record.request_id = ...` and returns `True`.</details>
<details><summary>Hint 3</summary>In tests, a helper fixture that registers a user and returns `{"Authorization": f"Bearer {token}"}` saves a lot of lines.</details>

### Expert stretch goals (optional)
1. Add refresh tokens: a `refresh_tokens` table, `POST /auth/refresh`, and logout that deletes the refresh token.
2. Add `verify_and_update` at login, so old hashes are upgraded automatically.
3. Add a `role` (`StrEnum`, Day 22) and a `require_role("admin")` dependency factory that returns 403.

---

## Self-check (tick honestly before saying "done")
- [ ] I can explain hash vs encrypt, and why salts matter.
- [ ] I can create and verify a JWT, and name the exceptions **without looking at this page**.
- [ ] I can write a `get_current_user` dependency and protect a whole router.
- [ ] I know when to answer 401, 403 and 404.
- [ ] I can write a middleware and explain what runs before and after `call_next`.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 41: Integration testing the API](day-41-integration-tests.md)
