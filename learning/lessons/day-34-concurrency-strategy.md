# Day 34: Concurrency Strategy: asyncio vs Threads vs Processes

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2, Drill 1 |
| 2 | Level 3, Drill 2, then Drill 3 if time allows |

**Today you will:**
- Understand the GIL and why threads don't speed up Python maths.
- Use thread pools for blocking I/O and process pools for heavy computing.
- Choose the right tool by measuring, not guessing.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–33, answer before opening)
1. What does `await asyncio.to_thread(f, x)` do?
2. What's the difference between I/O-bound and CPU-bound work?
3. How many threads does an asyncio program use for its tasks?
4. What does a `Semaphore(5)` do?
5. Why is `if __name__ == "__main__":` important when a file can be imported?

<details><summary>Answers</summary>

1. Runs the blocking function `f(x)` in a worker thread, without blocking the event loop.
2. I/O-bound waits (network, disk). CPU-bound computes.
3. One.
4. Lets at most 5 tasks into a section at once.
5. Code under it only runs when the file is run directly, not on import. You'll see why that's critical today.
</details>

---

## Level 1: Beginner: three ways to do several things

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Thread** | A separate line of execution inside one program. Threads share memory. |
| **Process** | A separate running program with its own memory. |
| **GIL** | Global Interpreter Lock: in standard CPython, only one thread runs Python code at any moment. |
| **Parallelism** | Things running at **the same instant** on different CPU cores. |
| **Pool / executor** | A ready group of threads or processes that run the jobs you submit. |

### The three tools
| Tool | How it works | Good for | Bad for |
|---|---|---|---|
| **asyncio** | 1 thread, tasks switch at `await` | thousands of network calls | CPU work, blocking libraries |
| **Threads** | several threads, the GIL lets one run Python at a time, but releases it while waiting for I/O | blocking I/O, old libraries without async | CPU-heavy Python code |
| **Processes** | several Python programs, each with its own GIL | CPU-heavy work on many cores | tiny tasks (startup and data copying cost) |

> 🧠 **Waiting → asyncio (or threads for blocking libraries). Computing → processes.**

### Why threads don't speed up maths
Two threads computing in Python take turns holding the GIL, so the total time stays about the same (often slightly worse).
But during `time.sleep`, a network read or a file read, the GIL is **released**, so other threads run. That's why threads still help with I/O.

### Step 1: `concurrent.futures`, one API for both pools
```python
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

def slow_square(n: int) -> int:
    return sum(i * i for i in range(n))

if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(slow_square, [5_000_000] * 4))
    with ProcessPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(slow_square, [5_000_000] * 4))
```
- `pool.map(func, items)` works like the built-in `map`, but runs the calls in the pool, and returns results **in order**.
- The `with` block waits for all jobs and shuts the pool down (Day 13).
- Switching between threads and processes is **one word**.

> ⚠️ On Windows, `ProcessPoolExecutor` **must** be inside `if __name__ == "__main__":`. Each worker process imports your
> file again. Without the guard, each worker would start its own pool, again and again → errors.

---

## Level 2: Intermediate: futures and measuring

### `submit` and `as_completed`
```python
from concurrent.futures import as_completed

with ThreadPoolExecutor(max_workers=8) as pool:
    futures = {pool.submit(download, url): url for url in urls}
    for future in as_completed(futures):
        url = futures[future]
        try:
            print(url, future.result())
        except Exception as error:
            print(url, "failed:", error)
```
- `pool.submit(func, *args)` returns a **Future**: a placeholder for a result that isn't ready yet.
- `future.result()` waits for it, and **re-raises** the job's exception if it failed.
- `as_completed` gives futures as they finish (fastest first). The dict maps each future back to its input.

### How many workers?
| Pool | Start with |
|---|---|
| Threads for I/O | 8–32 (`ThreadPoolExecutor` defaults to `min(32, cpu_count + 4)`) |
| Processes for CPU | the number of cores: `os.cpu_count()` (the default) |

More processes than cores only adds switching cost. Measure.

### What can be sent to a process
Arguments and results travel between processes by **pickling** (Python's own serialisation). Functions must be defined at
the **top level** of a module (no lambdas, no inner functions), and arguments must be picklable (numbers, strings, lists,
dicts, dataclasses… not open files or connections).

### Measure, don't guess
```python
import time

def timed(label: str, func: Callable[[], object]) -> None:
    start = time.perf_counter()
    func()
    print(f"{label:<12} {time.perf_counter() - start:6.2f}s")
```
Today's drills are all about measuring the same work three ways.

---

## Level 3: Advanced: mixing with asyncio

### Blocking library inside async code → threads
```python
async def fetch_legacy(url: str) -> str:
    return await asyncio.to_thread(legacy_blocking_get, url)
```
`to_thread` uses a shared default thread pool.

### CPU work inside async code → processes
```python
async def main() -> None:
    loop = asyncio.get_running_loop()
    with ProcessPoolExecutor() as pool:
        results = await asyncio.gather(
            *(loop.run_in_executor(pool, slow_square, n) for n in [5_000_000] * 4)
        )
```
`run_in_executor` wraps a pool job as something you can `await`. The event loop stays responsive while processes compute.

### Threads share memory → protect shared data
```python
import threading

counter = 0
lock = threading.Lock()

def add_many() -> None:
    global counter
    for _ in range(100_000):
        with lock:
            counter += 1
```
`counter += 1` is **not** atomic: two threads can read the same old value. Without the lock, the final count can be wrong.
Better still: avoid shared state. Return results from each job, and combine them at the end.

### Decision guide
1. Mostly waiting on the network, and an async library exists? → **asyncio**.
2. Waiting, but only a blocking library exists? → **threads** (`ThreadPoolExecutor` or `to_thread`).
3. Heavy Python computation? → **processes**.
4. Heavy computation inside NumPy/Pandas/compression? → often **threads** work, because those libraries release the GIL in C code.
5. Not sure? → **measure all three** (Drill 1).

---

## Level 4: Expert: professional notes
- **Free-threaded Python:** Python 3.13 has an experimental build without the GIL (`python3.13t`), officially supported from 3.14.
  `uv python install 3.13t` gets it. CPU-bound threads can then use all cores, but many C extensions aren't ready yet. Watch this space.
- **Subinterpreters** (`concurrent.interpreters`, 3.14) are another route to parallelism inside one process.
- **Process start methods:** Windows and macOS use *spawn* (re-import your module), Linux historically *fork*. Always write spawn-safe code: top-level functions and the `__main__` guard.
- **Chunking:** `pool.map(func, items, chunksize=100)` sends work in batches to processes, reducing overhead for many small jobs.
- **Amdahl's law:** if 20% of the work can't be parallelised, you can never get more than 5× faster, however many cores you add.
- **Outside one machine:** for work across many machines, use task queues (Celery, ARQ, Dramatiq; Day 43) instead of pools.

---

## Pitfalls
- **No `__main__` guard with `ProcessPoolExecutor` on Windows** → `RuntimeError` about the bootstrapping phase, or endless process spawning.
- **Lambdas or inner functions sent to a process pool** → `PicklingError` / `AttributeError: Can't pickle`.
- **Processes for tiny tasks** → slower than sequential, because of start-up and pickling cost.
- **Threads for CPU-heavy Python** → no speed-up (GIL).
- **Ignoring `future.result()`** → a job's exception is silently lost.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Choose | waiting → asyncio / threads · computing → processes |
| Pools | `with ThreadPoolExecutor(max_workers=8) as pool:` · `ProcessPoolExecutor()` |
| Run | `pool.map(func, items)` (ordered) · `pool.submit(func, *args)` → Future · `as_completed(futures)` |
| Results | `future.result()` (re-raises errors) |
| From async | `await asyncio.to_thread(f, x)` · `await loop.run_in_executor(pool, f, x)` |
| Shared data | `threading.Lock()` · better: no shared state |
| Windows | process pools only under `if __name__ == "__main__":` · top-level functions |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. What does `os.cpu_count()` show on your machine?
2. What does `sys._is_gil_enabled()` return (3.13+)?
3. In the REPL, try `ProcessPoolExecutor().submit(lambda: 1).result()`. What happens?
4. What does `threading.active_count()` show inside a `ThreadPoolExecutor` block with 4 jobs running?
5. What's in `help(ThreadPoolExecutor)` about `thread_name_prefix`?

<details><summary>Answers</summary>

1. Your number of logical cores.
2. `True` on the normal build. `False` on a free-threaded build with the GIL disabled.
3. A pickling error: lambdas can't be sent to another process.
4. 5 or more: the main thread plus the workers.
5. It names the worker threads, which makes logs and debuggers clearer.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/day34/`. All the logic is yours.

### Drill 1: Beginner: `practice/day34/cpu_bench.py`
**Goal:** see the GIL with your own eyes.

1. A CPU-heavy function: count the prime numbers below `n` the slow way (trial division). Pick `n` so one call takes ~1 s.
2. Run it 4 times: sequentially, with 4 threads, with 4 processes. Print the three times and the speed-up of each vs sequential.
3. Print `os.cpu_count()` and explain the numbers in a comment.

<details><summary>Hint 1</summary>`if __name__ == "__main__":` around everything that runs. The prime function stays at the top level.</details>
<details><summary>Hint 2</summary>`list(pool.map(count_primes, [n] * 4))`.</details>
<details><summary>Hint 3</summary>Expect: threads ≈ sequential, processes ≈ sequential / min(4, cores).</details>

### Drill 2: Intermediate: `practice/day34/io_bench.py`
**Goal:** the same comparison for waiting work.

A "blocking I/O" job: `time.sleep(0.5)` then return a value (pretend it's a blocking HTTP library).
Run 20 jobs: sequentially, with a `ThreadPoolExecutor(10)`, with a `ProcessPoolExecutor(4)`, and with asyncio using
`asyncio.sleep` (the async-native version). Print a table of the 4 times. Which wins and why? Answer in a comment.

<details><summary>Hint 1</summary>Sequential: 10 s. Threads (10): about 1 s.</details>
<details><summary>Hint 2</summary>Processes help too, but they're limited to 4 at once and slower to start.</details>
<details><summary>Hint 3</summary>A Rich table (Day 27) or aligned f-strings for the output.</details>

### Drill 3: Advanced: `practice/day34/mixed.py`
**Goal:** one async program using all three tools.

1. Fetch 10 URLs with `httpx.AsyncClient` (asyncio).
2. For each response, compute a SHA-256 hash of the body 2 000 times in a row (CPU-heavy) in a `ProcessPoolExecutor` via `run_in_executor`.
3. Save each result line to a file with a blocking `Path.write_text` via `asyncio.to_thread`.
4. A heartbeat task (Day 32, Drill 3) proves the loop stays responsive throughout.
5. Print the total time, and compare with doing the hashing directly inside the coroutine.

<details><summary>Hint 1</summary>`hashlib.sha256(data).digest()` in a loop, feeding each result back in.</details>
<details><summary>Hint 2</summary>The function for the process pool must be at the top level and take bytes, not a response object.</details>
<details><summary>Hint 3</summary>Create the process pool once, outside the per-URL work.</details>

### Expert stretch goals (optional)
1. Install the free-threaded build (`uv python install 3.13t`) and rerun Drill 1 with threads. Compare.
2. Show a race condition: 4 threads incrementing a shared counter 1 000 000 times without a lock. Then fix it.
3. Measure `chunksize` for 100 000 tiny jobs in a process pool: 1, 100, 10 000.

---

## Self-check (tick honestly before saying "done")
- [ ] I can explain the GIL and its effect in two sentences.
- [ ] I can choose asyncio, threads or processes for a given job, and say why.
- [ ] I can use `ThreadPoolExecutor` and `ProcessPoolExecutor` with `map` and `submit` **without looking at this page**.
- [ ] I know the Windows `__main__` rule for process pools.
- [ ] I can call blocking and CPU work from async code.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Review 5](review-5-days-26-34.md), then [Day 35: FastAPI fundamentals](day-35-fastapi-basics.md)
