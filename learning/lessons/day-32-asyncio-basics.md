# Day 32: asyncio & the Cooperative Event Loop

**Time:** 3 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up and Level 1 |
| 2 | Level 2 and Drill 1 |
| 3 | Level 3, then Drill 2 if time allows |

**Today you will:**
- Understand how one thread can wait for many network calls at the same time.
- Write `async def` functions, `await` them, and run them with `asyncio.run`.
- Fetch many URLs concurrently with `httpx.AsyncClient` and `asyncio.gather`, and measure the speed-up.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–31, answer before opening)
1. What does a generator function do when it reaches `yield` (Day 12)?
2. How do you measure elapsed time precisely?
3. Why did the uptime `watch` command take as long as all sites together?
4. What does `with httpx.Client() as client:` give you over `httpx.get`?
5. What does a context manager's `__exit__` guarantee?

<details><summary>Answers</summary>

1. It pauses, hands out a value, and continues from the same point on the next `next()`.
2. `time.perf_counter()` before and after.
3. Each check waited for the previous one to finish: one at a time.
4. Connection reuse, shared settings, and clean closing.
5. Cleanup runs, even if the block raised.
</details>

---

## Level 1: Beginner: waiting without blocking

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Concurrency** | Several tasks **in progress** at the same time (not necessarily running at the same instant). |
| **I/O-bound** | Slow because it **waits**: network, disk, database. |
| **CPU-bound** | Slow because it **computes**: maths, image processing. |
| **Coroutine** | The result of calling an `async def` function: a paused task, not yet running. |
| **`await`** | "Pause me here until this finishes, and let others run meanwhile." |
| **Event loop** | The scheduler that runs coroutines and switches between them whenever one `await`s. |

### The idea in one picture
```
Sequential:   [A waits......][B waits......][C waits......]      total = A + B + C
Concurrent:   [A waits......]
              [B waits......]
              [C waits......]                                     total ≈ the slowest
```
While A waits for the network, the CPU has nothing to do. asyncio lets B and C start in that time.
It's all **one thread**: tasks take turns **only at `await` points**. That's why it's called *cooperative*.

### Step 1: Your first coroutine
`practice/day32/demo.py`:
```python
import asyncio

async def greet(name: str, delay: float) -> str:
    await asyncio.sleep(delay)        # waits without blocking the loop
    return f"hello {name}"

async def main() -> None:
    result = await greet("Ada", 1.0)
    print(result)

asyncio.run(main())
```
✅ After 1 second: `hello Ada`.

| Piece | Meaning |
|---|---|
| `async def` | defines a coroutine function |
| `greet("Ada", 1.0)` | creates a coroutine object. **Nothing runs yet.** |
| `await greet(...)` | runs it and waits for its result |
| `asyncio.run(main())` | starts the event loop, runs `main` to the end, closes the loop. Call it **once**, at the top. |

### Step 2: Calling without `await` does nothing
In the REPL, use `python -m asyncio` (an async REPL where top-level `await` works):
```powershell
uv run python -m asyncio
```
| Type this | You should see |
|---|---|
| `async def f(): return 1` | nothing |
| `f()` | `<coroutine object f at 0x...>` and later a warning: `coroutine 'f' was never awaited` |
| `await f()` | `1` |

> 🧠 A coroutine must be **awaited** (or turned into a task). Forgetting `await` is the #1 asyncio bug.

### Step 3: Sequential vs concurrent
```python
import time

async def main() -> None:
    start = time.perf_counter()
    await greet("A", 1)
    await greet("B", 1)
    await greet("C", 1)
    print(f"sequential: {time.perf_counter() - start:.1f}s")     # 3.0s

    start = time.perf_counter()
    results = await asyncio.gather(greet("A", 1), greet("B", 1), greet("C", 1))
    print(results, f"gather: {time.perf_counter() - start:.1f}s")  # ['hello A', 'hello B', 'hello C'] 1.0s
```
`asyncio.gather(*coroutines)` runs them **concurrently** and returns their results **in the same order** you passed them.

---

## Level 2: Intermediate: real HTTP concurrency

### `httpx.AsyncClient`
Same API as Day 28, with `async with` and `await`:
```python
import httpx

async def fetch_status(client: httpx.AsyncClient, url: str) -> tuple[str, int]:
    response = await client.get(url)
    return url, response.status_code

async def main(urls: list[str]) -> None:
    async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
        results = await asyncio.gather(*(fetch_status(client, url) for url in urls))
    for url, status in results:
        print(status, url)
```
- `async with` is the async version of `with`: its setup and cleanup can `await`.
- `*(... for url in urls)` spreads a generator of coroutines into `gather` (Day 07's star).
- **One** client shared by all tasks: one connection pool.

### Errors in `gather`
By default, the **first** exception is raised by `gather`, and you lose the other results. To get everything back:
```python
results = await asyncio.gather(*coros, return_exceptions=True)
for r in results:
    if isinstance(r, Exception):
        print("failed:", r)
```
Tomorrow (Day 33) you'll learn `TaskGroup`, the modern, safer way to handle errors in groups of tasks.

### Tasks: start now, await later
```python
async def main() -> None:
    task = asyncio.create_task(greet("Ada", 2))   # starts running in the background right away
    print("doing other things")
    await asyncio.sleep(1)
    print(await task)                              # waits for the remaining ~1 second
```
`create_task` schedules a coroutine to run on its own. `gather` creates tasks for you internally.

### `async for` and `async with`
| Sync | Async version | Used when |
|---|---|---|
| `with` | `async with` | setup/cleanup needs to wait (clients, connections, locks) |
| `for` | `async for` | each next item needs to wait (streams, paginated APIs) |
| generator with `yield` | `async def` with `yield` | an async generator, consumed with `async for` |

---

## Level 3: Advanced: what blocks the loop

### The golden rule
> 🧠 Inside `async def`, **never call blocking code**. One blocking call freezes **all** tasks, because there is only one thread.

```python
async def bad() -> None:
    time.sleep(2)              # ❌ blocks the whole loop for 2 s
    httpx.get("https://...")   # ❌ sync HTTP blocks too
    Path("big.txt").read_text()  # ⚠️ blocks; usually short, but adds up

async def good() -> None:
    await asyncio.sleep(2)                   # ✅
    async with httpx.AsyncClient() as c:     # ✅
        await c.get("https://...")
    text = await asyncio.to_thread(Path("big.txt").read_text)   # ✅ runs in a worker thread
```

### See the damage yourself
Run three `bad()`-style tasks with `gather` and time it: 6 seconds instead of 2. Then replace `time.sleep` with
`await asyncio.sleep` and see 2 seconds. Drill 3 does exactly this.

### `asyncio.to_thread`: escape hatch for blocking code
`await asyncio.to_thread(func, arg1, arg2)` runs a normal (blocking) function in a background thread and awaits its result.
Good for old libraries without async support. Day 34 explains threads properly.

### Debug mode
`asyncio.run(main(), debug=True)` warns when a callback blocks the loop for more than 100 ms, and about never-awaited coroutines.

---

## Level 4: Expert: professional notes
- **async is for I/O-bound work.** It doesn't make maths faster. CPU-bound work needs processes (Day 34).
- **"Function colouring":** async functions can only be awaited from async functions. Keep the async part at the edges (HTTP, DB) and the pure domain sync.
- **Don't create an event loop yourself** (`get_event_loop`, `loop.run_until_complete`): old style. `asyncio.run` at the entry point is enough.
- **Keep references to tasks** from `create_task`. The loop holds only weak references, so an unreferenced task can be garbage-collected mid-run.
- **Cancellation:** `task.cancel()` raises `CancelledError` inside the task at its current `await`. Clean up with `try`/`finally`, and **re-raise** it.
- **uvloop** is a faster event loop for Linux/macOS servers. FastAPI's server uses it when installed.
- **Async ≠ parallel:** with one thread, two tasks never compute at the same moment. That also means fewer race conditions than with threads.

---

## Pitfalls
- **Forgetting `await`** → `coroutine was never awaited`, and the work never happens.
- **`asyncio.run` inside an async function** → `RuntimeError: asyncio.run() cannot be called from a running event loop`.
- **Blocking calls** (`time.sleep`, `requests`, sync `httpx`) inside `async def`.
- **Opening a new `AsyncClient` per request** → slow; share one.
- **Calling an async function from sync code** with just `f()` → nothing happens. Use `asyncio.run(f())` at the top level only.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Define / run | `async def main() -> None:` · `asyncio.run(main())` once |
| Wait | `await coro` · `await asyncio.sleep(1)` |
| Many at once | `results = await asyncio.gather(*coros)` (order kept) · `return_exceptions=True` |
| Background | `task = asyncio.create_task(coro)` … `await task` |
| HTTP | `async with httpx.AsyncClient(timeout=10) as client: await client.get(url)` |
| Blocking code | `await asyncio.to_thread(func, *args)` |
| REPL | `uv run python -m asyncio` (top-level `await`) |
| Rule | never block inside `async def` |

---

## REPL explorations (use `python -m asyncio`, `dir`, `help`)
1. What does `type(f())` show for an `async def f`?
2. What does `await asyncio.gather()` (no arguments) return?
3. What does `asyncio.current_task()` show in the async REPL?
4. What happens with `await asyncio.wait_for(asyncio.sleep(5), timeout=1)`?
5. What does `help(asyncio.gather)` say about cancellation?

<details><summary>Answers</summary>

1. `<class 'coroutine'>`.
2. `[]`.
3. The task running your REPL input.
4. `TimeoutError` after 1 second (Day 33 shows the newer `asyncio.timeout`).
5. If `gather` itself is cancelled, all its awaitables are cancelled too.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/day32/`. All the logic is yours.

### Drill 1: Beginner: `practice/day32/first_async.py`
**Goal:** see concurrency with timers.

1. `async def brew(drink: str, seconds: float) -> str` that sleeps and returns `"<drink> ready"`, printing when it starts.
2. Make coffee (3 s), tea (2 s) and toast (1 s): first one after another, then with `gather`. Print the results and both times.
3. Then start coffee with `create_task`, print `"reading news"` while it brews, and await it at the end.

Expected shape:
```
coffee started
...
sequential: 6.0s
coffee started
tea started
toast started
['coffee ready', 'tea ready', 'toast ready']
gather: 3.0s
```

<details><summary>Hint 1</summary>`print(f"{drink} started")` as the first line of `brew`.</details>
<details><summary>Hint 2</summary>Format the times with `:.1f`.</details>
<details><summary>Hint 3</summary>Note the order of the "started" lines with `gather`: why are they printed all at once?</details>

### Drill 2: Intermediate: `practice/day32/fetch_many.py`
**Goal:** fetch 25 URLs and measure the speed-up.

1. Build 25 URLs, e.g. `https://httpbin.org/delay/1` ×10, `https://example.com`, `https://www.python.org`, …
2. Fetch them sequentially with a **sync** `httpx.Client`, then concurrently with `AsyncClient` + `gather(return_exceptions=True)`.
3. For each, print status or error, then a summary: total time each way, and the speed-up factor.
4. Failures (timeouts, DNS errors) must be reported, not crash the program.

<details><summary>Hint 1</summary>A helper `async def fetch(client, url) -> tuple[str, int | str]` that catches `httpx.HTTPError` and returns the error text.</details>
<details><summary>Hint 2</summary>If httpbin.org is slow or down, use `https://postman-echo.com/delay/1` instead.</details>
<details><summary>Hint 3</summary>Speed-up = sequential time / concurrent time.</details>

### Drill 3: Advanced: `practice/day32/blocking_trap.py`
**Goal:** prove what blocks the event loop, then fix it.

1. A "heartbeat" task that prints a dot every 0.1 s for 3 seconds.
2. Run it together with a task that calls `time.sleep(2)`. Watch the dots stop. Count how many dots appear.
3. Fix it three ways and compare dot counts: `asyncio.sleep`, `asyncio.to_thread(time.sleep, 2)`, and `debug=True` to get the warning.
4. Explain in a comment why the fixed versions keep the heartbeat alive.

<details><summary>Hint 1</summary>`gather(heartbeat(), blocker())`.</details>
<details><summary>Hint 2</summary>The heartbeat can count its own dots and return the count.</details>
<details><summary>Hint 3</summary>With `debug=True`, look for "Executing ... took 2.0 seconds" in the output.</details>

### Expert stretch goals (optional)
1. Write an async generator `async def ticks(n, every)` and consume it with `async for`.
2. Cancel a running task after 1 second and show the `finally` cleanup running inside it.
3. Make your Day 31 uptime checker async and time a round with 10 sites against your Day 31 number.

---

## Self-check (tick honestly before saying "done")
- [ ] I can explain the event loop and "cooperative" in my own words.
- [ ] I can write `async def`, `await`, `asyncio.run` and `gather` **without looking at this page**.
- [ ] I know that calling a coroutine without `await` does nothing.
- [ ] I can fetch many URLs concurrently with one `AsyncClient`.
- [ ] I know what blocks the loop and how `to_thread` helps.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 33: Structured concurrency: TaskGroup, Semaphore, timeouts](day-33-taskgroup.md)
