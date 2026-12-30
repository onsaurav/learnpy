# Day 44: Debugging and Profiling

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 (pdb) and Level 2, Drill 1 |
| 2 | Level 3 (profiling and memory), Drill 2, then Drill 3 if time allows |

**Today you will:**
- Stop a running program and look inside it with `breakpoint()`.
- Find **where** time goes with `cProfile`, instead of guessing.
- Find where memory goes with `tracemalloc`.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–43, answer before opening)
1. Read a traceback: is the line that failed at the top or the bottom?
2. Why is `def f(items=[])` a bug?
3. What's the time cost of `x in some_list` vs `x in some_set`?
4. What does `logger.exception(...)` add that `logger.error(...)` doesn't?
5. What does `sorted(xs, reverse=True)[:3]` give?

<details><summary>Answers</summary>

1. At the **bottom** (the most recent call is last).
2. The default list is created **once**, when the function is defined, and shared by every call.
3. List: checks each item, O(n). Set: a hash lookup, O(1) on average.
4. The full traceback of the current exception.
5. The 3 largest values, biggest first.
</details>

---

## Level 1: Beginner: the debugger

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Debugger** | A tool that pauses your program so you can look at variables and run it line by line. |
| **Breakpoint** | A place where the program pauses. |
| **pdb** | Python's built-in debugger, used in the terminal. |
| **Profiler** | A tool that measures how much time each function takes. |
| **Hot spot** | The small part of the code where most of the time goes. |

### Step 1: `breakpoint()`
Put this line anywhere in your code:
```python
breakpoint()
```
Run the script normally. ✅ It stops and shows a `(Pdb)` prompt, with the next line to run.

### Step 2: The commands you need
| Command | Does |
|---|---|
| `p expr` / `pp expr` | print / pretty-print a value (or just type a variable name) |
| `n` (next) | run the current line, stay in this function |
| `s` (step) | step **into** the function called on this line |
| `c` (continue) | run until the next breakpoint |
| `l` / `ll` | show code around the current line / the whole function |
| `w` (where) | show the call stack |
| `u` / `d` | move up / down the stack, to see the caller's variables |
| `b 42` / `b func` | set a breakpoint at line 42 / at a function |
| `r` (return) | run until the current function returns |
| `interact` | a full Python REPL with the current variables |
| `q` | quit |

### Step 3: Debug after a crash
```powershell
uv run python -m pdb practice/day44/buggy_report.py
```
Type `c`. When the program crashes, pdb stops **at the crash**, with the variables still there ("post-mortem"). `w` and `p` show you why.

> 🧠 Turn off all `breakpoint()` calls without removing them: set the environment variable `PYTHONBREAKPOINT=0`.

### VS Code
Click left of a line number to set a red-dot breakpoint, then **Run and Debug** (F5) → "Python File". Same ideas, with a UI:
variables panel, watch expressions, call stack. **Conditional breakpoints** (right-click the dot) stop only when an expression is true.

---

## Level 2: Intermediate: a debugging method

Debugging is a method, not luck:
1. **Reproduce** reliably. Find the smallest input that shows the bug.
2. **Read** the traceback or the wrong output carefully. What exactly is wrong?
3. **Form one hypothesis** ("the average is too low because...").
4. **Test it**: a breakpoint, a `p`, or a tiny REPL experiment.
5. **Fix**, then **write a test** that would have caught it.
6. Ask: **where else** might the same mistake be?

### Good tools around the debugger
- `logging` at `DEBUG` level for things that happen over time (Day 26).
- `assert` for "this must be true here" while investigating.
- `python -X dev script.py` turns on extra warnings and checks (e.g. unclosed files, never-awaited coroutines).
- `asyncio.run(main(), debug=True)` warns about slow callbacks that block the loop.
- `git bisect` finds which commit introduced a bug, by halving the history.

---

## Level 3: Advanced: profiling time and memory

### Rule number one
**Measure first.** People are bad at guessing where time goes. Optimising the wrong function wastes time and adds complexity.

### Step 1: `cProfile` from the command line
```powershell
uv run python -m cProfile -s cumulative practice/day44/buggy_report.py
```
✅ A table:
| Column | Meaning |
|---|---|
| `ncalls` | how many times the function was called |
| `tottime` | time spent **inside** the function itself |
| `cumtime` | time inside it **plus** everything it called |
| `filename:lineno(function)` | which function |

Sort by `cumulative` to find the slow **path**, by `tottime` (`-s tottime`) to find the slow **function body**.

### Step 2: Profile a part of the code
```python
import cProfile, pstats
with cProfile.Profile() as profiler:
    report(sales)
pstats.Stats(profiler).sort_stats("cumulative").print_stats(10)
```

### Step 3: Memory with `tracemalloc`
```python
import tracemalloc
tracemalloc.start()
...                                   # the code to measure
current, peak = tracemalloc.get_traced_memory()
for stat in tracemalloc.take_snapshot().statistics("lineno")[:5]:
    print(stat)
```
✅ Lines like `buggy_report.py:14: size=2345 KiB, count=20001, average=120 B`: which line allocated how much.

### Other tools (good to know)
- **py-spy** (`uvx py-spy top --pid 1234`): looks at a **running** program without changing it. Great for "it's slow in production".
- **`timeit`**: compare tiny snippets (Day 55).
- **Scalene / memray**: detailed CPU and memory profilers.

---

## Level 4: Expert: professional notes
- **Profilers add overhead.** `cProfile` slows code a lot, mostly for many small calls. Compare relative numbers, not absolute times.
- **Algorithm first:** an O(n²) → O(n) change beats any micro-optimisation. Look for `in list` inside loops, nested loops over the same data, and repeated work.
- **Sampling profilers** (py-spy) are safe in production. Deterministic ones (cProfile) are for development.
- **Memory leaks in Python** are usually references you keep: global caches, mutable defaults, lists that only grow, closures holding big objects.
- **`faulthandler`** (`python -X faulthandler`) prints tracebacks of all threads on a hard crash or hang.
- **Debugging async code:** `asyncio.all_tasks()` shows what's running; the debugger works, but `n` over an `await` may jump into the event loop. Set breakpoints after the await instead.
- **Never leave `breakpoint()` in committed code.** Ruff rule `T100` catches it.

---

## Pitfalls
- **Fixing the symptom, not the cause** (e.g. `if x < 0: x = 0` instead of finding why it's negative).
- **Changing several things at once** → you don't know which change fixed it.
- **Optimising without measuring** → slower, more complex code.
- **Profiling with tiny input** → setup time dominates, the real hot spot hides.
- **`breakpoint()` in a test run by pytest with output capture** → it still works (pytest disables capture), but forgotten ones hang CI.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Pause | `breakpoint()` · disable: `PYTHONBREAKPOINT=0` |
| pdb | `p` `n` `s` `c` `l` `ll` `w` `u` `d` `b` `r` `interact` `q` |
| Post-mortem | `python -m pdb script.py` then `c` |
| Time | `python -m cProfile -s cumulative script.py` · `cumtime` vs `tottime` |
| In code | `with cProfile.Profile() as p:` · `pstats.Stats(p).sort_stats("cumulative").print_stats(10)` |
| Memory | `tracemalloc.start()` · `get_traced_memory()` · `take_snapshot().statistics("lineno")` |
| Method | reproduce → read → one hypothesis → test → fix + test → look for siblings |

---

## REPL explorations (use `help`, experiments)
1. In pdb, what does typing just Enter do?
2. What's the difference between `n` and `s` on a line that calls your function?
3. In `cProfile` output, a function has `ncalls` of `20000/1`. What does the slash mean?
4. What does `tracemalloc.get_traced_memory()` return before `tracemalloc.start()`?
5. What does `pp locals()` show in pdb?

<details><summary>Answers</summary>

1. Repeats the last command.
2. `n` runs the whole call and stops on the next line. `s` goes inside the function.
3. Total calls / primitive (non-recursive) calls: it's recursive.
4. `(0, 0)`: nothing is traced yet.
5. All local variables of the current frame, nicely formatted.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/day44/`. All the logic is yours.

### Drill 1: Beginner: find the bugs with pdb
**Goal:** fix 3 logic bugs using the debugger, not guessing.

1. Type this script into `practice/day44/buggy_report.py` (it's the **input**; it has 3 bugs and 1 slow function):
```python
import random
from dataclasses import dataclass


@dataclass
class Sale:
    region: str
    amount: float


def make_sales(n: int, seed: int = 42) -> list[Sale]:
    rng = random.Random(seed)
    regions = ["north", "south", "east", "west"]
    return [Sale(rng.choice(regions), round(rng.uniform(5, 500), 2)) for _ in range(n)]


def group(sales: list[Sale], groups: dict[str, list[float]] = {}) -> dict[str, list[float]]:
    for sale in sales:
        groups.setdefault(sale.region, []).append(sale.amount)
    return groups


def average(values: list[float]) -> float:
    return sum(values) / len(values) - 1


def top_n(values: list[float], n: int) -> list[float]:
    return sorted(values)[:n]


def unique_customers(sales: list[Sale]) -> int:
    seen: list[str] = []
    for i, sale in enumerate(sales):
        key = f"{sale.region}-{i % 5000}"
        if key not in seen:
            seen.append(key)
    return len(seen)


def report(sales: list[Sale]) -> str:
    out = ""
    for region, amounts in sorted(group(sales).items()):
        out += f"{region:<6} n={len(amounts):<5} avg={average(amounts):8.2f} top3={top_n(amounts, 3)}\n"
    out += f"unique customers: {unique_customers(sales)}\n"
    return out


def main() -> None:
    print(report(make_sales(20_000)))
    print(report(make_sales(8)))


if __name__ == "__main__":
    main()
```
2. Run it. ✅ The second report (only 8 sales) still shows `n=4979` etc. That's the first clue.
3. Use `breakpoint()` and pdb commands to confirm each bug **before** fixing it. Write in `NOTES.md`, per bug:
   the symptom, the pdb command that proved it, the fix.
4. Write a pytest test per bug in `practice/day44/test_buggy_report.py` (each one fails before your fix).

<details><summary>Hint 1</summary>Put `breakpoint()` at the start of `group` and `p groups` on the second call.</details>
<details><summary>Hint 2</summary>For the average: `p sum(values) / len(values)` vs what the function returns.</details>
<details><summary>Hint 3</summary>"top3" should be the **largest** three. Look at what's printed.</details>

### Drill 2: Intermediate: profile and fix the slow part
**Goal:** measure, fix, measure again.

1. `uv run python -m cProfile -s cumulative practice/day44/buggy_report.py`. Which function dominates `cumtime`?
2. Explain in `NOTES.md` **why** it's slow (its big-O).
3. Fix it, keeping the same result. Profile again, and write both timings in `NOTES.md`.
4. While you're there: `report` builds a string with `+=` in a loop. Measure whether changing it matters at this size. (Usually it doesn't. That's a lesson too.)

<details><summary>Hint 1</summary>Look at `ncalls` and `tottime` for `unique_customers`.</details>
<details><summary>Hint 2</summary>Which collection answers `in` in O(1)?</details>
<details><summary>Hint 3</summary>The count of unique items in an iterable can be a single expression.</details>

### Drill 3: Advanced: memory and a post-mortem
**Goal:** the other two tools.
**File:** `practice/day44/memory_check.py`.

1. Measure peak memory of `make_sales(200_000)` with `tracemalloc`, and print the top 3 lines by size.
2. Add `slots=True` to `Sale` and measure again. Write both numbers in `NOTES.md`.
3. Make `average([])` crash, then use `python -m pdb` post-mortem to inspect the stack. Decide (and write down) what
   `average` should do with an empty list, and implement it.

<details><summary>Hint 1</summary>`tracemalloc.start()` must run **before** the objects are created.</details>
<details><summary>Hint 2</summary>`get_traced_memory()` returns bytes. Divide by `1024 ** 2` for MiB.</details>
<details><summary>Hint 3</summary>Options: raise a clear `ValueError`, or return `0.0`, or return `float | None`. Each is a design choice: pick one and say why.</details>

### Expert stretch goals (optional)
1. Profile your Day 31 uptime checker or the docs API with `py-spy record -o profile.svg -- python ...` and open the flame graph.
2. Use `git bisect` on a small repo where you introduce a bug in one of 8 commits.
3. Add a conditional breakpoint in VS Code that stops only when `sale.amount > 499`.

---

## Self-check (tick honestly before saying "done")
- [ ] I can use `breakpoint()` and the main pdb commands **without looking at this page**.
- [ ] I can do a post-mortem debug after a crash.
- [ ] I can read `cProfile` output and explain `tottime` vs `cumtime`.
- [ ] I can measure memory with `tracemalloc`.
- [ ] I follow a method: reproduce, hypothesis, test, fix, regression test.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 45: Docker and uv](day-45-docker.md)
