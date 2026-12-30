# Day 51: Capstone: JWT Auth and Outbound Webhooks

**Time:** 3 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 (auth), Drill 1 |
| 2 | Level 2 (the dispatcher), Drill 2 |
| 3 | Level 3 and 4 (reliability), Drill 3 |

**Today you will:**
- Replace the temporary user with real registration, login and JWT tokens.
- Deliver signed webhooks with `httpx.AsyncClient`, in a background worker, with retries.
- Record every delivery so users can see what happened.

> Build day: this brings together Days 28, 33, 40 and 43. Try every step from memory first.

---

## Warm-up (5 min, from Days 01–50, answer before opening)
1. Which claim holds the user id in your JWT, and what type must it be?
2. Which exception covers all bad tokens in PyJWT?
3. Why does a worker catch `Exception` around each job?
4. How does a receiver verify an HMAC signature safely?
5. Why shouldn't the worker use the request's session?

<details><summary>Answers</summary>

1. `sub`, a string.
2. `jwt.InvalidTokenError`.
3. So one bad job can't kill the worker; it logs and continues.
4. Compute the HMAC of the raw body with the shared secret and compare with `hmac.compare_digest`.
5. That session is closed after the response; the worker needs its own, one per job.
</details>

---

## Level 1: Beginner: real auth

### `security.py`
- `hash_password`, `verify_password` (pwdlib Argon2).
- `create_access_token(user_id, minutes=None)` and `decode_access_token(token) -> int` (raises your `InvalidCredentials` on any `jwt.InvalidTokenError`).

### Replace the temporary dependency
`get_current_user` in `deps.py`: `OAuth2PasswordBearer(tokenUrl="/v1/auth/token")` → decode → load the user → inactive or missing → `InvalidCredentials`.
Your Day 50 handler turns it into a 401 with `WWW-Authenticate: Bearer`.

### Step-by-step check in `/docs`
1. `POST /v1/auth/register` → 201.
2. Click **Authorize**, log in with the email and password.
3. `GET /v1/auth/me` → your user. `GET /v1/tasks` → 200.
4. Log out in the Authorize dialog → `GET /v1/tasks` → 401.

---

## Level 2: Intermediate: the dispatcher (`webhooks/dispatcher.py`)

### The flow
```
TaskService.complete()  →  events.publish(owner, "task.completed", payload)
DeliveryPublisher.publish:  find active webhooks of owner for this event → one Delivery row each (pending) → after commit, queue delivery ids
worker:  take id → own session → load delivery + webhook → sign + POST → update row (success / failed, attempts, last_error)
```

### The request each webhook receives
```
POST <webhook.url>
Content-Type: application/json
X-TaskHook-Event: task.completed
X-TaskHook-Delivery: 42
X-TaskHook-Signature: sha256=<hex hmac of the body with webhook.secret>

{"event": "task.completed", "delivered_at": "...", "data": {...task fields...}}
```

### Lifespan
Startup: one shared `httpx.AsyncClient(timeout=httpx.Timeout(5.0))`, the queue, N worker tasks, re-queue pending deliveries.
Shutdown: drain with a timeout, cancel workers, `aclose()` the client. Put the dispatcher object on `app.state`.

### Queue after commit
The service commits, **then** the ids go into the queue. If you queue before commit, the worker may look for a row that doesn't exist yet (or never will, after a rollback).
A simple way: the publisher collects ids in a list; the unit-of-work (or the router dependency, after commit) hands them to the dispatcher.

---

## Level 3: Advanced: reliability

| Concern | Your solution |
|---|---|
| Slow receiver | client timeout (5 s) |
| Flaky receiver | retries: max 5 attempts, backoff 1, 2, 4, 8 s (configurable, 0 in tests) |
| Bad URL / 4xx | no retry, mark `failed` with the status code |
| App restart | pending rows re-queued at startup |
| Duplicate delivery | the worker skips rows already `success`; receivers de-duplicate with `X-TaskHook-Delivery` |
| Many deliveries | N workers = at most N in flight |
| Visibility | `GET /v1/webhooks/{id}/deliveries` + structured logs with delivery id and attempt |

### Security: SSRF
A user gives you a URL and your server calls it. They could point it at `http://localhost:8000/...` or your cloud's internal addresses.
Production systems block private and loopback addresses. At minimum: allow only `https` in production, and note the risk in an ADR. (A setting `allow_insecure_webhooks: bool` for local dev.)

---

## Level 4: Expert: notes
- **Receivers should answer fast** (2xx) and process later. Document that in your API docs.
- **Signature with a timestamp** (`t=...,v1=...` over `f"{t}.{body}"`) stops replaying old requests; receivers reject old timestamps.
- **Secret rotation:** allow two active secrets during a change.
- **Disable webhooks** that fail N times in a row, and tell the owner.
- **Ordering is not guaranteed** with several workers and retries. Include a timestamp or version in payloads.
- **Testing outbound HTTP:** `httpx.MockTransport` in unit tests; a local receiver app for manual tests.

---

## Pitfalls
- **`tokenUrl` without the `/v1` prefix** → the Authorize button in `/docs` fails.
- **Signing a dict, sending different bytes** → signatures never match. Sign exactly the bytes you send (`content=body`).
- **A new `AsyncClient` per delivery** → no connection reuse, slower. One shared client.
- **Queueing before commit** → "delivery not found" in the worker.
- **No timeout** → one hanging receiver blocks a worker forever.
- **Logging the webhook secret** → leaked. Log ids, not secrets.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Auth | register → `/auth/token` (form) → `Authorization: Bearer` → `get_current_user` |
| Token | `{"sub": str(id), "exp": now + minutes}` · catch `jwt.InvalidTokenError` |
| Sign | `body = json.dumps(payload).encode()` · `hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()` |
| Send | shared `AsyncClient(timeout=...)` · `await client.post(url, content=body, headers=...)` |
| Retry | 5xx / network: backoff · 4xx: stop · cap attempts |
| Order | commit → queue ids → worker loads rows |
| Lifespan | client + queue + workers + re-queue pending · drain, cancel, `aclose()` |

---

## REPL explorations
1. Sign the same payload twice with `json.dumps` and a different key order. Same signature?
2. `httpx.Timeout(5.0)`: which four timeouts does it set?
3. What does `httpx.AsyncClient().post(...)` raise when nothing listens on the port?
4. Decode one of your tokens' payload (base64): what's inside?
5. Which delivery rows exist after completing a task when the user has two webhooks, only one subscribed to `task.completed`?

<details><summary>Answers</summary>

1. No: different bytes, different HMAC. Use `sort_keys=True` or sign the exact bytes sent.
2. connect, read, write and pool.
3. `httpx.ConnectError`.
4. `sub` and `exp` (and anything else you added).
5. One: only for the subscribed webhook.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/capstone/src/taskhook/`.

### Drill 1: Beginner: `security.py` + real `get_current_user`
- Hashing, token create/decode, the real dependency, `/v1/auth/*` working end-to-end in `/docs`.
- Unit tests for `security.py`: hash/verify, token round trip, expired token, wrong key.

<details><summary>Hint 1</summary>`minutes=-1` gives an expired token for tests.</details>
<details><summary>Hint 2</summary>Settings: `secret_key: SecretStr`, `access_token_minutes: int = 30`.</details>
<details><summary>Hint 3</summary>`decode_access_token` returns `int(payload["sub"])`; a non-numeric `sub` is also invalid.</details>

### Drill 2: Intermediate: `webhooks/dispatcher.py`
- `DeliveryPublisher` (creates rows), `WebhookDispatcher` (queue, workers, `deliver`, sign), wired in the lifespan.
- Completing a task delivers to a test receiver (any URL from `https://webhook.site` or a tiny local FastAPI app).

<details><summary>Hint 1</summary>A `Dispatcher.enqueue(ids: list[int])` method, called after commit.</details>
<details><summary>Hint 2</summary>`session_factory` (not a session) is what the dispatcher receives at startup.</details>
<details><summary>Hint 3</summary>A local receiver: a second small FastAPI app on port 9000 that prints headers and body.</details>

### Drill 3: Advanced: reliability + tests
- Retries/backoff with settings, no retry on 4xx, re-queue at startup, skip already-delivered rows.
- `tests/unit/test_dispatcher.py` with `MockTransport`: success, retry then success, 4xx no retry, timeout → failed after max attempts, signature verifies.
- An ADR on SSRF and what you did about it.

<details><summary>Hint 1</summary>Inject the `httpx.AsyncClient` into the dispatcher, so tests pass one with a `MockTransport`.</details>
<details><summary>Hint 2</summary>The handler can raise `httpx.ConnectTimeout("...", request=request)` to simulate a timeout.</details>
<details><summary>Hint 3</summary>`ipaddress.ip_address(...)` has `.is_private` and `.is_loopback`. Resolving the host name first is the hard part: note it.</details>

### Expert stretch goals (optional)
1. Timestamped signatures (`t=...,v1=...`) and a receiver that rejects requests older than 5 minutes.
2. `POST /v1/webhooks/{id}/test` sends a `ping` event on demand.
3. Auto-disable a webhook after 10 consecutive failures, with an event of its own.

---

## Self-check (tick honestly before saying "done")
- [ ] Register, login and protected routes work with real tokens.
- [ ] I can explain the publish → commit → queue → worker flow **without looking at this page**.
- [ ] Webhooks are signed, retried correctly and recorded.
- [ ] The dispatcher has unit tests with `MockTransport`.
- [ ] `pytest`, `ruff`, `mypy` are green.
- [ ] Drill 1 done. (Drills 2–3 are a bonus, but Drill 2 is needed for Day 52.)

**Next:** [Day 52: Capstone: the integration test suite](day-52-capstone-integration-tests.md)
