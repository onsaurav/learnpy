# Day 33: Structured Concurrency: TaskGroup, Semaphores & Timeouts

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2, Drill 1 |
| 2 | Level 3, Drill 2, then Drill 3 if time allows |

**Today you will:**
- Run groups of tasks safely: if one fails, the others are cancelled cleanly.
- Limit how many tasks run at once (so you don't flood a server).
- Put deadlines on slow operations.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–32, answer before opening)
1. What does `asyncio.gather` return, and in which order?
2. What happens when one coroutine in `gather` raises (without `return_exceptions`)?
3. What does `create_task` do differently from `await coro`?
4. What freezes the event loop?
5. What does `except*` handle (Day 08)?

<details><summary>Answers</summary>

1. A list of results in the same order as the coroutines.
2. `gather` raises that first exception. The others keep running in the background, unwatched.
3. It starts the coroutine as a background task right away. `await` runs it and waits for it.
4. Blocking calls like `time.sleep` or sync I/O inside `async def`.
5. `ExceptionGroup`s: it catches matching errors from a group of several.
</details>

---

## Level 1: Beginner: `TaskGroup`

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Structured concurrency** | Tasks are started inside a block and all **finish before the block ends**. No forgotten background tasks. |
| **TaskGroup** | asyncio's tool for that: `async with asyncio.TaskGroup() as tg:`. |
| **Cancellation** | Asking a task to stop. It gets a `CancelledError` at its current `await`. |
| **Semaphore** | A counter that lets at most N tasks into a section at once. |
| **Timeout / deadline** | A time limit after which the operation is cancelled. |

### Step 1: The shape
```python
import asyncio

async def work(name: str, seconds: float) -> str:
    await asyncio.sleep(seconds)
    return f"{name} done"

async def main() -> None:
    async with asyncio.TaskGroup() as tg:
        t1 = tg.create_task(work("a", 1))
        t2 = tg.create_task(work("b", 2))
    # here, BOTH tasks are finished
    print(t1.result(), t2.result())

asyncio.run(main())
```
✅ After 2 seconds: `a done b done`.

- `tg.create_task(...)` starts a task **owned by the group**.
- The `async with` block **waits for all of them** before continuing.
- `task.result()` gives the return value, after the block.

### Step 2: When one task fails
```python
async def boom() -> None:
    await asyncio.sleep(0.5)
    raise ValueError("boom")

async def main() -> None:
    try:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(work("slow", 5))
            tg.create_task(boom())
    except* ValueError as group:
        print("caught:", group.exceptions)
```
✅ After **0.5** seconds (not 5): `caught: (ValueError('boom'),)`.

What happened:
1. `boom` raised.
2. The group **cancelled** `work("slow", 5)` immediately.
3. It waited until everything stopped, then raised an `ExceptionGroup` with all errors.

> 🧠 With `TaskGroup`, no task outlives its block, and no error is silently lost. That's why it's preferred over `gather` in new code.

### `gather` vs `TaskGroup`
| | `gather` | `TaskGroup` |
|---|---|---|
| On first error | raises it; others keep running | cancels the others, waits, raises all errors as a group |
| Errors | first one only (or `return_exceptions=True`) | an `ExceptionGroup` → handle with `except*` |
| Results | a list in order | `task.result()` per task |
| Use for | simple "run these, give me all results" where errors are returned as values | new code, anything where failures matter |

---

## Level 2: Intermediate: limits and timeouts

### Limit concurrency with a `Semaphore`
Starting 1000 requests at once can overload the server (or get you blocked). Limit it:
```python
limit = asyncio.Semaphore(5)

async def fetch(client: httpx.AsyncClient, url: str) -> int:
    async with limit:                 # at most 5 tasks inside this block at once
        response = await client.get(url)
        return response.status_code
```
All tasks are **created**, but only 5 at a time get past `async with limit:`. The rest wait their turn.

### Timeouts with `asyncio.timeout`
```python
async def main() -> None:
    try:
        async with asyncio.timeout(2.0):
            await work("slow", 5)
    except TimeoutError:
        print("gave up after 2 s")
```
- Everything inside the block must finish within 2 seconds, or it's cancelled and `TimeoutError` is raised **at the block**.
- Use it **per request** (inside `fetch`) for "each call max 2 s", or around a whole group for "everything within 10 s".
- Older code uses `asyncio.wait_for(coro, timeout=2)`. Same idea, one coroutine only.

### Errors as values when you want all results
Sometimes one failed URL shouldn't cancel the rest. Catch inside each task, and return a result object:
```python
async def safe_fetch(client: httpx.AsyncClient, url: str) -> tuple[str, int | None, str | None]:
    try:
        async with asyncio.timeout(3):
            r = await client.get(url)
        return url, r.status_code, None
    except (TimeoutError, httpx.HTTPError) as error:
        return url, None, type(error).__name__
```
Inside a `TaskGroup`, these tasks never raise, so the group never cancels siblings. Each task decides what is fatal.

---

## Level 3: Advanced: queues, cancellation, shutdown

### Producer / consumer with `asyncio.Queue`
```python
async def producer(queue: asyncio.Queue[str], urls: list[str]) -> None:
    for url in urls:
        await queue.put(url)

async def worker(name: str, queue: asyncio.Queue[str]) -> None:
    while True:
        url = await queue.get()
        try:
            ...  # fetch url
        finally:
            queue.task_done()
```
Main:
```python
queue: asyncio.Queue[str] = asyncio.Queue(maxsize=100)
async with asyncio.TaskGroup() as tg:
    workers = [tg.create_task(worker(f"w{i}", queue)) for i in range(5)]
    await producer(queue, urls)
    await queue.join()              # wait until every item got task_done()
    for w in workers:
        w.cancel()                  # workers loop forever, so stop them
```
- `maxsize` creates **back-pressure**: the producer waits when the queue is full.
- 5 workers = at most 5 fetches at a time, like a semaphore, but with a steady pool of workers.
- Cancelling the workers inside the group is fine: the group treats their `CancelledError` as normal.

### Writing cancel-friendly code
```python
async def worker(...) -> None:
    try:
        while True:
            ...
    finally:
        await cleanup()       # runs on cancel too
```
If you catch `CancelledError` yourself, **re-raise it**. Swallowing it breaks `TaskGroup` and `timeout`.

### `asyncio.Lock` and `Event`
| Tool | Use |
|---|---|
| `asyncio.Lock()` | only one task at a time in a section (e.g. refreshing a shared token) |
| `asyncio.Event()` | one task signals, others wait: `await event.wait()` / `event.set()` |
| `asyncio.Semaphore(n)` | at most n tasks in a section |

---

## Level 4: Expert: professional notes
- **Structured concurrency** came from Trio and is now standard asyncio (3.11+). `anyio` offers the same model for libraries that support both asyncio and Trio.
- **Rate limiting ≠ concurrency limiting.** A semaphore limits how many at once; "10 per second" needs a token bucket or `asyncio.sleep` spacing.
- **`asyncio.timeout_at(deadline)`** uses an absolute deadline: good when several steps share one time budget.
- **Graceful shutdown** of a long-running service: catch the stop signal, stop accepting work, `queue.join()` with a timeout, then cancel workers.
- **Retry with backoff inside each task**, not around the whole group (Day 14 + Day 28 rules).
- **`asyncio.as_completed(coros)`** yields results as they finish, not in order. Good for progress bars.
- **Python 3.13+:** `TaskGroup` and `timeout` are mature; prefer them to `wait`, `wait_for` and `gather` in new code.

---

## Pitfalls
- **Using `except ValueError` around a `TaskGroup`** → doesn't catch: it raises an `ExceptionGroup`. Use `except*`.
- **Creating 10 000 tasks without a limit** → memory spikes and server overload. Semaphore or queue.
- **Swallowing `CancelledError`** with a broad `except BaseException` or `except asyncio.CancelledError: pass`.
- **Awaiting `queue.join()` when workers crashed** → waits forever. The `TaskGroup` turns a crash into an error instead.
- **A timeout around blocking code** doesn't work: the loop is blocked, so it can't cancel anything.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Group | `async with asyncio.TaskGroup() as tg: t = tg.create_task(coro)` → `t.result()` after |
| Errors | `except* ValueError as group:` → `group.exceptions` |
| Limit | `sem = asyncio.Semaphore(5)` · `async with sem:` |
| Timeout | `async with asyncio.timeout(2.0):` → `TimeoutError` |
| Queue | `q.put` · `q.get` · `q.task_done()` · `await q.join()` |
| Cancel | `task.cancel()` · cleanup in `finally` · re-raise `CancelledError` |
| Sync tools | `Lock` · `Event` · `Semaphore` |

---

## REPL explorations (use `python -m asyncio`, `dir`, `help`)
1. What does `asyncio.Semaphore(2)._value` show, then after one `await sem.acquire()`?
2. What does `asyncio.Queue(maxsize=1)` do on the second `await q.put(...)` without a `get`?
3. What does `t.result()` raise for a task that isn't finished?
4. What's `TimeoutError is asyncio.TimeoutError`?
5. What happens to `tg.create_task(...)` after the `async with` block has ended?

<details><summary>Answers</summary>

1. `2`, then `1` (a private attribute, just for exploring).
2. It waits forever (until someone calls `get`). That's back-pressure.
3. `InvalidStateError: Result is not set.`
4. `True` (since 3.11).
5. `RuntimeError`: the group is closed.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/day33/`. All the logic is yours.

### Drill 1: Beginner: `practice/day33/taskgroup_basics.py`
**Goal:** see `TaskGroup` succeed and fail.

1. Run 3 `work` tasks in a group and print their results after the block.
2. Run them again with a 4th task that raises `ValueError` after 0.5 s. Catch it with `except*`. Show (with prints in a
   `finally` inside `work`) that the slow tasks were cancelled, and print the total time.
3. Run a task inside `asyncio.timeout(1)` that needs 3 seconds. Print the `TimeoutError` message.

<details><summary>Hint 1</summary>In `work`: `try: await asyncio.sleep(s) finally: print(f"{name} finished or cancelled")`.</details>
<details><summary>Hint 2</summary>`except asyncio.CancelledError:` inside `work`, print, then `raise`, shows the cancel explicitly.</details>
<details><summary>Hint 3</summary>Total time should be about 0.5 s in part 2.</details>

### Drill 2: Intermediate: `practice/day33/bounded_fetch.py`
**Goal:** upgrade Day 32's fetcher: 5 at a time, 3 s per request.

1. 25 URLs (some slow like `https://httpbin.org/delay/5`, some invalid like `https://no-such-host.invalid`).
2. `TaskGroup` + `Semaphore(5)` + `asyncio.timeout(3)` per request, errors returned as values.
3. Print a live line as each request **starts** and **ends**, showing how many are active (never more than 5).
4. Summary: ok / timeout / error counts and the total time.

<details><summary>Hint 1</summary>Keep a counter of active requests, increase it after entering the semaphore and decrease it in `finally`.</details>
<details><summary>Hint 2</summary>One shared `AsyncClient` for all tasks.</details>
<details><summary>Hint 3</summary>`collections.Counter` (Day 11) for the summary.</details>

### Drill 3: Advanced: `practice/day33/pipeline_queue.py`
**Goal:** a producer/consumer pipeline with clean shutdown.

1. A producer puts 50 "jobs" (numbers) into a `Queue(maxsize=10)`.
2. 4 workers "process" each job (random sleep 0.05–0.3 s) and put results into a second queue.
3. A collector reads the results queue and keeps a running total.
4. After all jobs are done, everything stops cleanly: no warnings, no stuck tasks. Print the total, the time,
   and how many jobs each worker did.
5. Bonus: a global deadline of 5 s with `asyncio.timeout`. If it hits, report how many jobs were finished.

<details><summary>Hint 1</summary>`await jobs.join()` then cancel the workers, then `await results.join()` and cancel the collector.</details>
<details><summary>Hint 2</summary>Pass `random.Random(seed)` in, so runs are reproducible (Day 25).</details>
<details><summary>Hint 3</summary>A `Counter` keyed by worker name records the work per worker.</details>

### Expert stretch goals (optional)
1. Add a rate limit of 10 requests **per second** to Drill 2 (not just 5 at once).
2. Use `asyncio.as_completed` with a Rich progress bar (Day 27).
3. Make your uptime monitor (Day 31) use `TaskGroup` + `Semaphore` for its checks, and time 10 sites.

---

## Self-check (tick honestly before saying "done")
- [ ] I can write a `TaskGroup` and handle its errors with `except*` **without looking at this page**.
- [ ] I can explain why `TaskGroup` is safer than `gather`.
- [ ] I can limit concurrency with a `Semaphore`.
- [ ] I can put a timeout on one call or on a whole group.
- [ ] I can build a queue with workers and shut it down cleanly.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 34: asyncio vs threads vs processes](day-34-concurrency-strategy.md)
