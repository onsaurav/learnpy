# Day 43: Background Tasks and Workers

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2, Drill 1 |
| 2 | Level 3 and 4, Drill 2, then Drill 3 if time allows |

**Today you will:**
- Answer requests quickly and do slow work afterwards.
- Run a long-lived worker inside the app with an `asyncio.Queue`.
- Know when a real task queue (ARQ, Celery and others) is the right tool.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–42, answer before opening)
1. What does `asyncio.Queue.get()` do when the queue is empty (Day 33)?
2. What does `queue.task_done()` pair with?
3. What does `task.cancel()` do to a task blocked on `await queue.get()`?
4. What runs before and after `yield` in a lifespan function (Day 35)?
5. Which status code says "accepted, will be processed later"?

<details><summary>Answers</summary>

1. Waits (without blocking the loop) until an item arrives.
2. `await queue.join()`, which waits until every item put has been marked done.
3. Raises `CancelledError` inside the task at that `await`.
4. Before: startup. After: shutdown.
5. 202 Accepted.
</details>

---

## Level 1: Beginner: `BackgroundTasks`

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Background task** | Work done after the response has been sent. |
| **Worker** | A loop that takes jobs from a queue and does them, one after another. |
| **Task queue / broker** | A separate system (Redis, RabbitMQ) holding jobs, so they survive restarts and can be shared by many workers. |
| **Retry with backoff** | Try again after a failure, waiting longer each time (1 s, 2 s, 4 s...). |
| **Idempotent** | Doing it twice has the same effect as doing it once. Required for anything that might be retried. |

### The problem
A user creates a document. You want to send a webhook to another system. That call may take 2 seconds, or fail.
The user shouldn't wait for it.

### Step 1: `BackgroundTasks`
```python
from fastapi import BackgroundTasks

@router.post("/documents", status_code=201)
async def create_document(payload: DocumentIn, background: BackgroundTasks, ...) -> DocumentOut:
    doc = await repo.create(payload)
    background.add_task(notify_created, doc.id)        # function + its arguments
    return doc
```
FastAPI sends the response **first**, then runs `notify_created(doc.id)`. ✅ The client gets its 201 immediately.

Rules:
- `add_task` takes the function and its arguments. **Don't call it**: `add_task(f, x)`, not `add_task(f(x))`.
- `async def` functions run on the event loop; plain `def` functions run in a thread pool.
- Errors in a background task are **logged**, but the client never sees them (the response is already sent).

### When `BackgroundTasks` is enough
Small, quick, "nice to have" jobs: send an email, write an audit log, clear a cache.
If the server restarts, pending tasks are **lost**. That's the limit.

---

## Level 2: Intermediate: a queue worker in the lifespan

### Why
`BackgroundTasks` runs each job right after its own request. A **worker** gives you control: one place for retries,
a limit on how many jobs run at once, and a clean shutdown.

### The shape
```
lifespan startup:  queue = asyncio.Queue(); worker_task = asyncio.create_task(worker(queue)); app.state.queue = queue
endpoint:          await request.app.state.queue.put(job)          → return 202 immediately
worker loop:       job = await queue.get(); try: handle(job) finally: queue.task_done()
lifespan shutdown: wait a little for the queue to drain, then worker_task.cancel()
```

### Step 1: The worker function
```python
async def worker(queue: asyncio.Queue[WebhookJob], client: httpx.AsyncClient) -> None:
    while True:
        job = await queue.get()
        try:
            await deliver(client, job)
        except Exception:
            logger.exception("delivery failed: %s", job)
        finally:
            queue.task_done()
```
> 🧠 The `except Exception` is deliberate here: a worker must **never** die because of one bad job. Log it and continue.
> `CancelledError` is not an `Exception` subclass, so cancelling still works.

### Step 2: Start and stop it
In the lifespan: create the queue and an `httpx.AsyncClient`, `create_task(worker(...))`, put the queue on `app.state`,
`yield`, then `cancel()` the task and `await` it inside `try/except asyncio.CancelledError`, and close the client.

✅ (as in "you should see") in a quick experiment with `TestClient`: the response comes back with 202, the job appears
in your log shortly after, and "worker stopped" is logged when the `with TestClient(app)` block ends.

### Step 3: Retries with backoff
```python
for attempt in range(1, max_attempts + 1):
    try:
        ...; return
    except httpx.HTTPError:
        if attempt == max_attempts: raise
        await asyncio.sleep(base_delay * 2 ** (attempt - 1))
```
Retry on network errors and 5xx answers. **Don't** retry 4xx: the request itself is wrong, it will fail again.

---

## Level 3: Advanced: delivery records and graceful shutdown

### Record every attempt
A `WebhookDelivery` row: `id`, `document_id`, `url`, `status` (`pending` / `success` / `failed`), `attempts`,
`last_error`, `created_at`, `delivered_at`. The endpoint creates it as `pending`; the worker updates it.
Now delivery state is visible (`GET /deliveries`) and survives a restart. A startup step can re-queue `pending` rows.

### The worker needs its own session
The request's session is closed once the response is sent. The worker opens **its own** session per job:
`async with SessionLocal() as session: ...`. Never pass a request session to a background job.

### Graceful shutdown
```python
try:
    await asyncio.wait_for(queue.join(), timeout=5)      # let in-flight jobs finish
except TimeoutError:
    logger.warning("shutdown with %d jobs left", queue.qsize())
worker_task.cancel()
```

### Several workers
Start N worker tasks reading the same queue: N jobs run at once, a natural concurrency limit. Store them in a list and cancel them all.

### Signing webhooks
The receiver must be sure it's really you. Send a header with an HMAC of the body:
`hmac.new(secret, body, hashlib.sha256).hexdigest()`. The receiver computes the same and compares with `hmac.compare_digest`.

---

## Level 4: Expert: when to use a real task queue
| Need | In-process (today) | Task queue (ARQ, Celery, Dramatiq, RQ...) |
|---|---|---|
| Jobs survive a restart | only with your DB records | yes, the broker stores them |
| Several app servers | each has its own queue | one shared queue |
| CPU-heavy jobs | block your API | run on separate worker machines |
| Scheduled jobs (every hour) | write it yourself | built in |
| Extra infrastructure | none | Redis or RabbitMQ to run and watch |

- **ARQ** is an asyncio-native queue on Redis: `async def` jobs, retries, cron jobs. A natural next step for async apps.
- **Celery** is the long-standing, feature-rich option. Its core is sync.
- **At-least-once delivery:** queues may run a job twice (after a crash mid-job). Make jobs idempotent: check the delivery row's status first.
- **The outbox pattern:** write the job row in the **same** transaction as the business change, and a worker picks it up.
  Then you can never "save the document but lose the webhook".
- **Observability:** log job id, attempt and duration. A queue size that keeps growing means workers are too slow.

---

## Pitfalls
- **`add_task(f(x))`** → `f` runs right away, and its result (often `None`) is added as the task.
- **Using the request's DB session in a background job** → "session is closed" errors.
- **A worker without `try/except` around each job** → the first bad job kills the worker silently. Nothing processes again.
- **Forgetting `task_done()`** → `queue.join()` waits forever at shutdown.
- **Blocking code in an async worker** (`time.sleep`, `requests.get`) → freezes the whole API.
- **Never-ending retries** → a bad URL fills the queue forever. Always cap the attempts.
- **Keeping a task only in a local variable** → it can be garbage-collected. Store it (on `app.state` or in a set).

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Simple | `background: BackgroundTasks` · `background.add_task(func, arg1, arg2)` |
| Queue | `asyncio.Queue()` · `await q.put(x)` · `await q.get()` · `q.task_done()` · `await q.join()` |
| Worker | `while True:` + `try/except Exception/finally: task_done()` |
| Lifecycle | `create_task` in startup · `cancel()` + `await` in shutdown · keep a reference |
| Retry | cap attempts · `sleep(base * 2 ** (n - 1))` · don't retry 4xx |
| Status | `202 Accepted` for "queued" |
| Real queues | ARQ (async, Redis) · Celery · idempotent jobs · outbox pattern |

---

## REPL explorations (use `python -m asyncio`, experiments)
1. Is `asyncio.CancelledError` a subclass of `Exception`? (`issubclass(...)`)
2. What does `queue.put_nowait(x)` do on a full `asyncio.Queue(maxsize=1)`?
3. In a `BackgroundTasks` function that raises, what does the client see?
4. What does `hmac.compare_digest("abc", "abd")` return, and why not use `==`?
5. Make `asyncio.Queue(maxsize=2)` and `await q.put(...)` three times without a consumer. What happens?

<details><summary>Answers</summary>

1. `False`: it's a `BaseException` subclass (since Python 3.8).
2. Raises `asyncio.QueueFull`.
3. Nothing: the response was already sent. The error shows in the server log.
4. `False`. `compare_digest` takes the same time whatever the input, so attackers can't guess the signature from timing.
5. The third `put` waits forever (backpressure). In the REPL it hangs until you press Ctrl+C.
</details>

---

## Drills (write every line yourself, no copy-paste)

Everything goes in `practice/docs_api/`. All the logic is yours.

### Drill 1: Beginner: `BackgroundTasks` audit log
**Goal:** respond first, log after.

**Requirements:**
- `write_audit(action: str, document_id: int, user_id: int)` appends a JSON line to `logs/audit.jsonl`.
- Create, update and delete document endpoints add it as a background task.
- A test (with `TestClient`) checks the line was written after the request.

<details><summary>Hint 1</summary>`json.dumps({...})` + `"\n"`, opened in append mode (`"a"`).</details>
<details><summary>Hint 2</summary>With `TestClient`, background tasks have finished when the call returns.</details>
<details><summary>Hint 3</summary>Make the log path a setting, so the test can use `tmp_path`.</details>

### Drill 2: Intermediate: webhook worker
**Goal:** a queue worker that delivers webhooks.
**File:** `app/webhooks.py`.

**Requirements:**
- A `WebhookJob` frozen dataclass: `url`, `event` (e.g. `"document.created"`), `payload: dict[str, object]`.
- `deliver(client, job)` POSTs the JSON, with retries (max 3) and exponential backoff, no retry on 4xx.
- The lifespan starts one worker and shuts it down cleanly (drain with a timeout, then cancel).
- A setting `webhook_url: str | None`. When set, creating a document queues a job and the endpoint still returns quickly.
- `tests/test_webhooks.py`: `deliver` with `httpx.MockTransport` (Day 28): success first try, success after two 500s, no retry after a 400.

<details><summary>Hint 1</summary>`response.raise_for_status()` raises `httpx.HTTPStatusError`; check `exc.response.status_code` to decide whether to retry.</details>
<details><summary>Hint 2</summary>Make `base_delay` a parameter, so tests can pass `0` and run instantly.</details>
<details><summary>Hint 3</summary>A `MockTransport` handler can count calls with a list or `itertools.count` and answer differently each time.</details>

### Drill 3: Advanced: delivery records, signing and recovery
**Goal:** reliable, observable webhooks.

**Requirements:**
- A `WebhookDelivery` model + migration, created as `pending` in the same transaction as the document.
- The worker opens its own session, updates `attempts`, `status`, `last_error`, `delivered_at`.
- `GET /deliveries?status=failed` lists deliveries for the current user's documents.
- An `X-Signature: sha256=<hex>` header with an HMAC of the body (secret from settings).
- At startup, re-queue all `pending` deliveries.

<details><summary>Hint 1</summary>Put only the delivery **id** in the queue. The worker loads the row itself.</details>
<details><summary>Hint 2</summary>Sign the exact bytes you send: build the body with `json.dumps(...).encode()` and pass `content=body`.</details>
<details><summary>Hint 3</summary>Check the status first in the worker: if a row is already `success`, skip it. That's your idempotency.</details>

### Expert stretch goals (optional)
1. Run 3 workers on the same queue and log which worker took each job.
2. Write a small receiver app (a second FastAPI app on another port) that verifies the signature.
3. Read the ARQ docs (allowed: it's research, not a drill) and write in `NOTES.md` how your worker would map to ARQ.

---

## Self-check (tick honestly before saying "done")
- [ ] I can add a background task correctly and know its limits.
- [ ] I can write a queue worker that survives bad jobs, **without looking at this page**.
- [ ] I can start and stop a worker cleanly in the lifespan.
- [ ] I can write retries with backoff and know what not to retry.
- [ ] I can explain when a real task queue is needed, and what idempotent means.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 44: Debugging and profiling](day-44-debugging-profiling.md)
