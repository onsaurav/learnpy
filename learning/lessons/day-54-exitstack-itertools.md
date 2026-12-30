# Day 54: `ExitStack` and Advanced itertools

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2 (itertools), Drill 1 |
| 2 | Level 3 and 4 (`ExitStack`), Drill 2, then Drill 3 if time allows |

**Today you will:**
- Use `itertools` to replace hand-written loops with clear, lazy building blocks.
- Merge and group large, sorted streams without loading them into memory.
- Manage a **variable** number of resources safely with `ExitStack`.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–53, answer before opening)
1. What's the difference between an iterable and an iterator (Day 13)?
2. What happens when you loop over the same generator twice?
3. Write a `with` statement that opens two files at once.
4. What does `@contextmanager` turn a generator function into?
5. What does `sorted(rows, key=itemgetter("city"))` need to be fast?

<details><summary>Answers</summary>

1. An iterable can give an iterator (`iter(x)`); an iterator gives values one by one (`next(it)`) and gets used up.
2. The second loop gets nothing: the generator is exhausted.
3. `with open(a) as fa, open(b) as fb:` (or the parenthesised form over several lines).
4. A context manager: the code before `yield` is setup, after is cleanup.
5. Nothing special: `itemgetter` is fast. Sorting is O(n log n).
</details>

---

## Level 1: Beginner: the everyday itertools

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Lazy** | Produces values only when asked, one at a time. Memory use stays small. |
| **Run** | Consecutive equal items: `aaa` in `aaabba`. |
| **Running total** | Each output is the sum (or max, ...) of everything so far. |
| **Resource** | Something that must be closed or released: a file, a connection, a lock. |

### Try each in the REPL (`from itertools import *`)
| Tool | Example | Result |
|---|---|---|
| `pairwise` | `list(pairwise([1, 2, 3, 4]))` | `[(1, 2), (2, 3), (3, 4)]` |
| `batched` | `list(batched("abcdefg", 3))` | `[('a','b','c'), ('d','e','f'), ('g',)]` |
| `accumulate` | `list(accumulate([1, 2, 3, 4]))` | `[1, 3, 6, 10]` |
| `accumulate` + `max` | `list(accumulate([3, 1, 4, 1, 5], max))` | `[3, 3, 4, 4, 5]` |
| `chain.from_iterable` | `list(chain.from_iterable([[1, 2], [3]]))` | `[1, 2, 3]` |
| `islice` | `list(islice(count(10), 3))` | `[10, 11, 12]` |
| `zip_longest` | `list(zip_longest("ab", "xyz", fillvalue="-"))` | `[('a','x'), ('b','y'), ('-','z')]` |
| `product` | `list(product("ab", [1, 2]))` | `[('a',1), ('a',2), ('b',1), ('b',2)]` |
| `combinations` | `list(combinations("abc", 2))` | `[('a','b'), ('a','c'), ('b','c')]` |

✅ Each returns an **iterator**: wrap it in `list(...)` to see it, or loop over it.

### Real uses
- Differences between readings: `[b - a for a, b in pairwise(values)]`.
- Insert into the database in chunks of 500: `for chunk in batched(rows, 500): ...`.
- A balance over time: `accumulate(transactions)`.

---

## Level 2: Intermediate: `groupby` and `heapq.merge`

### `groupby` groups **runs**, not all equal items
```python
>>> [(k, list(g)) for k, g in groupby("aaabbcaa")]
[('a', ['a','a','a']), ('b', ['b','b']), ('c', ['c']), ('a', ['a','a'])]
```
✅ `a` appears twice: `groupby` only groups **consecutive** items. To group everything, **sort by the same key first**:
```python
for city, people in groupby(sorted(rows, key=by_city), key=by_city):
    ...
```
> 🧠 Each group `g` is tied to the main iterator. Moving to the next key makes the old group empty. Use it (or `list(g)`) right away.

### `heapq.merge`: merge sorted streams lazily
```python
>>> import heapq
>>> list(heapq.merge([1, 4, 7], [2, 5], [3, 6, 9]))
[1, 2, 3, 4, 5, 6, 7, 9]
```
Works with any number of **already sorted** iterables (open files too!), and a `key=`. Memory: one item per input, not all the data.
Perfect for merging log files sorted by time.

### When to use `groupby` vs a dict
- Data already sorted, or a stream too big for memory → `groupby`.
- Unsorted data that fits in memory → `defaultdict(list)` is simpler and O(n).

---

## Level 3: Advanced: `ExitStack`

### The problem
`with open(a) as fa, open(b) as fb:` works for a **fixed** number of files. What about "all the files in a folder"? Opening them in a loop
without `with` leaks handles if anything fails halfway.

### `ExitStack` collects context managers at run time
```python
from contextlib import ExitStack

with ExitStack() as stack:
    files = [stack.enter_context(path.open()) for path in paths]
    ...                                 # use them
# all files closed here, in reverse order, even after an exception
```

### Other `ExitStack` tools
| Method | Does |
|---|---|
| `stack.enter_context(cm)` | enters `cm` and schedules its exit |
| `stack.callback(func, *args)` | schedules any cleanup function |
| `stack.pop_all()` | moves the cleanups to a new stack (keep resources open after a successful setup) |
| `AsyncExitStack` + `await stack.enter_async_context(cm)` | the same for `async with` resources |

Cleanups run in **reverse** order (last in, first out):
```python
>>> with ExitStack() as st:
...     st.callback(print, "cleanup 1"); st.callback(print, "cleanup 2"); print("body")
body
cleanup 2
cleanup 1
```

### "All or nothing" setup with `pop_all`
Open 3 connections. If the third fails, close the first two; if all succeed, keep them open for later:
inside the `with`, after all succeed, `self._stack = stack.pop_all()`. Later, `self._stack.close()`.

---

## Level 4: Expert: notes
- **Lazy pipelines:** chain generators and itertools so data flows through one item at a time. A 10 GB log can be filtered with tiny memory.
- **`tee`** copies an iterator, but buffers everything one copy is ahead by. Often `list()` is simpler and honest about memory.
- **`more-itertools`** (a third-party package) has many more recipes (`chunked`, `windowed`, `partition`). The docs of `itertools` also list recipes.
- **`AsyncExitStack`** is what FastAPI uses to run your `yield` dependencies' cleanup.
- **`contextlib.suppress(FileNotFoundError)`**, `closing(obj)`, `nullcontext()` (a do-nothing manager for optional resources) are small tools worth knowing.
- **`batched(..., strict=True)`** (3.13) raises `ValueError` if the last batch is short.

---

## Pitfalls
- **`groupby` on unsorted data** → the same key appears several times.
- **Saving `groupby` groups for later** → they're empty when you come back.
- **Reusing an exhausted iterator** → silent empty results.
- **`heapq.merge` on unsorted inputs** → output silently not sorted.
- **Opening files in a loop without `ExitStack`** → leaked handles when one fails.
- **`product`/`permutations` on big inputs** → explodes in size (n! permutations).

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Neighbours | `pairwise(xs)` |
| Chunks | `batched(xs, n)` |
| Running | `accumulate(xs)` · `accumulate(xs, max)` |
| Flatten | `chain.from_iterable(lists)` |
| Slice lazily | `islice(it, n)` |
| Group | `groupby(sorted(xs, key=k), key=k)` → runs only |
| Merge sorted | `heapq.merge(*sorted_iterables, key=...)` |
| Many resources | `with ExitStack() as s: s.enter_context(cm)` · `s.callback(f)` · `s.pop_all()` |

---

## REPL explorations (use `help`, experiments)
1. `list(batched("abcdefg", 3, strict=True))`?
2. `list(accumulate([1, 2, 3], operator.mul, initial=10))`?
3. Keep groups from `groupby` in a list without `list(g)`, then print them. What do you see?
4. `help(heapq.merge)`: what does `reverse=True` require of the inputs?
5. In an `ExitStack`, the body raises. Do the callbacks still run? In which order?

<details><summary>Answers</summary>

1. `ValueError: batched(): incomplete batch`.
2. `[10, 10, 20, 60]`.
3. Empty groups, except possibly the last one.
4. Each input must be sorted from largest to smallest.
5. Yes, in reverse order of registration; the exception then continues.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/day54/`. All the logic is yours.

### Drill 1: Beginner: `itertools_tour.py`
**Goal:** one small function per tool, each tested.

**Requirements:** typed functions, each a few lines, plus a test file `test_itertools_tour.py`:
- `deltas(values) -> list[float]` (pairwise differences)
- `chunks(items, size) -> list[list[T]]`
- `running_max(values) -> list[int]`
- `flatten(nested) -> list[T]`
- `first_n_even(n) -> list[int]` using `count` + a filter + `islice`
- `compress_runs("aaabbc") -> "a3b2c1"` using `groupby`

<details><summary>Hint 1</summary>`TypeVar`-free generics in 3.13: `def chunks[T](items: Iterable[T], size: int) -> list[list[T]]:`.</details>
<details><summary>Hint 2</summary>`sum(1 for _ in g)` counts a group without building a list.</details>
<details><summary>Hint 3</summary>`filter(lambda n: n % 2 == 0, count())` is lazy and infinite: `islice` stops it.</details>

### Drill 2: Intermediate: `merge_logs.py`
**Goal:** merge sorted logs lazily, then group.

**Setup:** create `practice/day54/logs/a.log`, `b.log`, `c.log`, each with 5–10 lines like
`2026-12-30T10:00:03 INFO  api   user logged in`, **sorted by time** within each file, times interleaving across files.

**Requirements:**
- Open all files in `logs/` with an `ExitStack` (any number of files).
- Parse lines lazily (a generator), merge by timestamp with `heapq.merge`, print the merged log.
- Then print counts per level, and per minute, using `groupby` on the merged (sorted) stream.

```
10:00  INFO=3  WARN=1
10:01  INFO=2  ERROR=1
```

<details><summary>Hint 1</summary>A generator `parse(file)` yields `(timestamp, level, source, message)` tuples; tuples sort by the first item.</details>
<details><summary>Hint 2</summary>`key=lambda e: e.timestamp[:16]` groups by minute (`2026-12-30T10:00`).</details>
<details><summary>Hint 3</summary>You can't loop over the merged iterator twice: decide what to print in one pass, or merge twice.</details>

### Drill 3: Advanced: `resources.py`
**Goal:** all-or-nothing setup with `ExitStack.pop_all`.

**Requirements:**
- A fake `Connection` context manager class that prints open/close and can be told to fail on open.
- `ConnectionPool(names)`: opens all connections; if one fails, the already-opened ones are closed and the error is re-raised;
  if all succeed, they stay open until `pool.close()` (or the pool is used in `with`).
- An async version with `AsyncExitStack` and an async fake connection.
- Tests checking the open/close order in both the failure and success cases.

<details><summary>Hint 1</summary>Record events in a list passed to each fake connection, instead of printing, to test the order.</details>
<details><summary>Hint 2</summary>`with ExitStack() as stack: ...open all...; self._stack = stack.pop_all()`.</details>
<details><summary>Hint 3</summary>Make `ConnectionPool` a context manager itself: `__enter__` returns `self`, `__exit__` calls `self._stack.close()`.</details>

### Expert stretch goals (optional)
1. Process a 1 GB generated file with a lazy pipeline and show (with `tracemalloc`) that memory stays small.
2. Implement your own `pairwise` and `batched` as generator functions and compare speed with `timeit` (Day 55).
3. Read the itertools "recipes" section in `help(itertools)` or the docs, and implement `sliding_window`.

---

## Self-check (tick honestly before saying "done")
- [ ] I can use `pairwise`, `batched`, `accumulate`, `chain`, `islice` **without looking at this page**.
- [ ] I know `groupby` groups runs, and to sort first.
- [ ] I can merge sorted streams with `heapq.merge`.
- [ ] I can manage a variable number of resources with `ExitStack`, including `pop_all`.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 55: Performance and memory](day-55-performance.md)
