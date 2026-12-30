# Day 55: Performance and Memory

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2, Drill 1 |
| 2 | Level 3 and 4, Drill 2, then Drill 3 if time allows |

**Today you will:**
- Measure small pieces of code correctly with `timeit`.
- Get big speed-ups from better algorithms and data structures, not tricks.
- Cut memory use with `__slots__`, generators and the right containers.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–54, answer before opening)
1. What's the first rule of optimisation (Day 44)?
2. What does `cumtime` mean in `cProfile` output?
3. What does `@dataclass(slots=True)` change?
4. Which is faster for "is x in it?": a list or a set? Why?
5. What does `tracemalloc.get_traced_memory()` return?

<details><summary>Answers</summary>

1. Measure first. Don't guess.
2. Time in the function plus everything it calls.
3. Instances get `__slots__`: no `__dict__`, less memory, slightly faster attribute access, no new attributes.
4. A set: it uses a hash lookup (O(1) average); a list checks each item (O(n)).
5. `(current, peak)` bytes allocated since `start()`.
</details>

---

## Level 1: Beginner: measuring small things

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Big-O** | How the work grows with input size: O(1) constant, O(log n), O(n) linear, O(n log n), O(n²) quadratic. |
| **Micro-benchmark** | Timing a tiny snippet many times. |
| **Hot path** | The code that runs most often; the only place optimisation matters. |
| **Overhead** | Fixed extra cost per operation (a function call, an object creation). |

### Step 1: `timeit` from the command line
```powershell
uv run python -m timeit -s "s = list(range(10_000))" "9999 in s"
uv run python -m timeit -s "s = set(range(10_000))" "9999 in s"
```
✅ Something like `2000 loops, best of 5: 40 usec per loop` vs `20000000 loops, best of 5: 15 nsec per loop`.
The set is **thousands** of times faster here, and the gap grows with size.

`-s` is setup (run once, not timed). `timeit` picks the number of loops for you and reports the best of 5 runs.

### Step 2: `timeit` in code
```python
import timeit
timeit.timeit("''.join(parts)", setup="parts = [str(i) for i in range(1000)]", number=1000)
```
Returns total seconds for `number` runs. Divide to get per-run time.

### Big-O you must recognise
| Operation | list | dict / set | deque |
|---|---|---|---|
| `x in c` | O(n) | O(1) | O(n) |
| append / add at end | O(1) | O(1) | O(1) |
| insert / pop at **front** | O(n) | — | O(1) |
| get by index `c[i]` | O(1) | (by key) O(1) | O(n) in the middle |
| sort | O(n log n) | — | — |

---

## Level 2: Intermediate: algorithmic wins

These patterns give 10×–1000× speed-ups. Look for them first:
| Slow pattern | Fast pattern |
|---|---|
| `if x in some_list` inside a loop | build a `set` once, before the loop |
| nested loops to match two lists | build a `dict` index of one list, loop over the other |
| `list.pop(0)` / `insert(0, x)` in a loop | `collections.deque` |
| `s += piece` in a loop for big strings | collect parts in a list, `"".join(parts)` once |
| recomputing the same result | cache it: a dict, or `functools.cache` |
| sorting to get the top 3 of a million | `heapq.nlargest(3, items)` |
| counting with `if k in d: d[k] += 1 else ...` | `Counter` / `defaultdict(int)` |
| searching a sorted list item by item | `bisect.bisect_left` (O(log n)) |

### Built-ins are fast
`sum`, `min`, `max`, `sorted`, `any`, `all`, `str.join`, comprehensions and `map` run their loops in C.
A comprehension is usually faster than the same `for` + `append` loop.

### Avoid repeated attribute lookups in very hot loops
Rarely needed, but real: `append = result.append` before a loop of millions saves the lookup each time. Measure before doing it.

---

## Level 3: Advanced: memory

### `__slots__`
Each normal instance has a `__dict__`. With 100 000 small objects, that adds up:
| 100 000 instances of a 2-field dataclass | Memory (measured with `tracemalloc`) |
|---|---|
| `@dataclass` | about 12 MiB |
| `@dataclass(slots=True)` | about 8 MiB |

Exact numbers vary by Python version; the ratio is the point. Slots also forbid adding new attributes by mistake.

### Generators instead of lists
`sum(x * x for x in range(10_000_000))` uses almost no memory. `sum([x * x for x in range(10_000_000)])` builds a 10-million-item list first.
When you only loop once, a generator is enough.

### Right-size your containers
- `array.array("d", ...)` stores numbers compactly (8 bytes each), unlike a list of `float` objects (about 32 bytes each with the pointer).
- `tuple` is a bit smaller than `list` (`sys.getsizeof((1,2,3))` → 64, `[1,2,3]` → 88).
- `sys.getsizeof` measures only the container itself, not the objects inside. `tracemalloc` measures real allocations.

### Caching with limits
`@functools.cache` keeps every result forever. `@functools.lru_cache(maxsize=1024)` keeps the most recent 1024. Unbounded caches are a common "memory leak".

---

## Level 4: Expert: notes
- **Python 3.13 notes:** the free-threaded build (no GIL, separate install) and the experimental JIT exist. Neither is the default; don't rely on them yet.
- **When pure Python is too slow:** NumPy/Polars for numbers and tables, compiled extensions (Cython, Rust via PyO3), or multiprocessing for CPU-heavy work (Day 34).
- **I/O usually dominates** in web apps: a database query (milliseconds) costs more than thousands of Python operations (nanoseconds each). Fix N+1 queries before micro-optimising.
- **Benchmarks lie easily:** warm-up, caching, input size and machine noise. Use realistic data, repeat, compare relative numbers.
- **`pyperf`** gives more stable benchmarks than `timeit` (it runs several processes and checks variance).
- **Readability is a cost too.** Keep the clear version unless the measurement says the fast version matters.

---

## Pitfalls
- **Optimising without a profile** → effort on code that takes 1% of the time.
- **Timing with `time.time()` once** → noise. Use `timeit` or `perf_counter` over many runs.
- **Including setup in the timed part** → you measure the wrong thing.
- **`sys.getsizeof` on a list** to measure "everything" → only the list's pointers.
- **`functools.cache` on a method** → keeps `self` alive forever (a memory leak). Cache module-level functions, or use `cached_property`.
- **Premature `__slots__` everywhere** → no benefit for a few objects, and less flexibility.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Time | `python -m timeit -s "setup" "stmt"` · `timeit.timeit(stmt, setup=..., number=n)` |
| Containers | `set`/`dict` for lookups · `deque` for both ends · `heapq.nlargest` · `bisect` · `Counter` |
| Strings | `"".join(parts)` |
| Memory | `slots=True` · generators · `array` · `tracemalloc` (not `getsizeof`) |
| Cache | `functools.cache` · `lru_cache(maxsize=...)` · not on methods |
| Order of work | profile → algorithm → data structure → built-ins → micro-tricks (rarely) |

---

## REPL explorations (use `timeit`, `sys`, `tracemalloc`)
1. `python -m timeit "[x*x for x in range(1000)]"` vs a `for` loop with `append`: which wins, by how much?
2. `sys.getsizeof([])`, then after appending one item, then after 5 items. Why does it jump?
3. `heapq.nlargest(3, data)` vs `sorted(data)[-3:]` on a million items: time both.
4. Add an attribute to a `slots=True` instance: what error?
5. `functools.lru_cache` on a recursive Fibonacci: time `fib(30)` with and without it.

<details><summary>Answers</summary>

1. The comprehension, usually by 20–50%.
2. Lists over-allocate: they grow in steps, so appends are O(1) on average.
3. `nlargest` is clearly faster: O(n log k) vs O(n log n).
4. `AttributeError: 'B' object has no attribute 'z' and no __dict__ for setting new attributes`.
5. Without: hundreds of milliseconds (exponential). With: microseconds.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/day55/`. All the logic is yours.

### Drill 1: Beginner: `timeit_lab.py`
**Goal:** measure 6 pairs of alternatives and explain the results.

**Requirements:** for each pair, time both with `timeit` (same data, sizes 1 000 and 100 000), print a table, and write one sentence on **why**:
1. `in` list vs `in` set
2. `+=` strings vs `"".join`
3. `for` + `append` vs a comprehension
4. `list.pop(0)` loop vs `deque.popleft()` loop
5. `sorted(...)[:3]` vs `heapq.nsmallest(3, ...)`
6. manual counting dict vs `Counter`

<details><summary>Hint 1</summary>A helper `bench(stmt: str, setup: str, number: int) -> float` returning microseconds per run.</details>
<details><summary>Hint 2</summary>`globals=` argument of `timeit.timeit` lets you time your own functions without string setup.</details>
<details><summary>Hint 3</summary>For pop loops, copy the data in setup, so every run starts full: use `timeit.repeat` with `number=1` and new setup each time.</details>

### Drill 2: Intermediate: `slow_report.py` → `fast_report.py`
**Goal:** a 10×+ speed-up through algorithms.

1. Write `slow_report.py` **naively on purpose**: generate 50 000 orders (`customer_id`, `product_id`, `amount`) and 5 000 customers; for each customer, find their orders by looping over all orders; find each customer's top product by counting with nested loops; collect the "VIP" customers in a list and check `in` that list later.
2. Profile it (Day 44), then write `fast_report.py` with the same output, using indexes (dicts), `Counter` and sets.
3. A test proves both produce the same result on a small dataset. Write timings in a comment.

<details><summary>Hint 1</summary>Build `orders_by_customer: dict[int, list[Order]]` once with `defaultdict(list)`.</details>
<details><summary>Hint 2</summary>`Counter(o.product_id for o in orders).most_common(1)`.</details>
<details><summary>Hint 3</summary>Use a fixed `random.Random(seed)` so both scripts see the same data.</details>

### Drill 3: Advanced: `slots_memory.py`
**Goal:** measure memory choices.

**Requirements:** with `tracemalloc`, measure 200 000 objects as: a plain class, a dataclass, `slots=True` dataclass, a `NamedTuple`, a tuple, and columns in `array.array`. Print a sorted table (MiB) and write a short conclusion: when would you pick each?

<details><summary>Hint 1</summary>Stop and restart `tracemalloc` (or take snapshots) for each measurement, and delete the objects in between.</details>
<details><summary>Hint 2</summary>`gc.collect()` before each measurement makes numbers more stable.</details>
<details><summary>Hint 3</summary>The columnar version: one `array("d")` per field instead of one object per row.</details>

### Expert stretch goals (optional)
1. Benchmark the same task with `pyperf` and compare its stability with `timeit`.
2. Try Python 3.13's free-threaded build (`uv python install 3.13t`) with a CPU-bound thread pool, and compare with the normal build.
3. Port the hot loop of Drill 2 to NumPy or Polars and compare.

---

## Self-check (tick honestly before saying "done")
- [ ] I can time code correctly with `timeit` **without looking at this page**.
- [ ] I can name the big-O of the main operations on list, dict, set and deque.
- [ ] I know the slow patterns and their fixes.
- [ ] I can measure memory and explain when `__slots__` helps.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 56: Zero-search algorithm katas](day-56-algorithm-katas.md)
