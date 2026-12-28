# Day 13: Context Managers

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1, and `@contextmanager` in Level 2 |
| 2 | Rest of Level 2, Drill 1, Level 3, then Drill 2 if time allows |

**Today you will:**
- Understand what `with` does and why it matters.
- Write your own `with` blocks in a few lines.
- Make sure clean-up always happens, even after an error.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–12, answer before opening)
1. When does `finally` run?
2. What does `yield` do to a function?
3. What does `next(g)` do on a new generator?
4. How do you open a file for appending, with the right encoding?
5. What does `Counter("banana").most_common(1)` give?

<details><summary>Answers</summary>

1. Always, whether there was an error or not.
2. Hands out a value and pauses there.
3. Runs the body up to the first `yield`.
4. `path.open("a", encoding="utf-8")`
5. `[('a', 3)]`
</details>

---

## Level 1: Beginner: why `with` exists

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Resource** | Something you must give back: an open file, a lock, a connection. |
| **Context manager** | An object that knows what to do at the start and the end of a `with` block. |
| **Set-up / clean-up** | The work before / after the block. |

### Step 1: See the problem
```python
from pathlib import Path
path = Path("demo.txt")
f = path.open("w", encoding="utf-8")
f.write("hello")
f.close()
```
If `write` raised an error, `close()` would never run. The file would stay open, and the text might never reach the disk.

### Step 2: The safe version by hand
```python
f = path.open("w", encoding="utf-8")
try:
    f.write("hello")
finally:
    f.close()
```
This is correct, but long. You'd need it every time.

### Step 3: The same thing with `with`
```python
with path.open("w", encoding="utf-8") as f:
    f.write("hello")
```
| Type this | You should see |
|---|---|
| `f.closed` | `True` |

The file is closed as soon as the block ends.

> 🧠 `with` = "set up, run my block, and **always** clean up".

### Step 4: Test it with an error
```python
try:
    with path.open(encoding="utf-8") as f:
        raise ValueError("oops")
except ValueError:
    print("closed:", f.closed)
```
✅ You see `closed: True`. The error got out, but the file was closed first.

Clean up: `path.unlink()`.

### Step 5: What comes after `as`?
Whatever the context manager hands you. For files, it's the open file. Some hand you nothing, and then you leave out the `as`.

### Context managers you'll meet
| Code | Clean-up at the end |
|---|---|
| `with path.open() as f:` | Closes the file |
| `with tempfile.TemporaryDirectory() as name:` | Deletes the folder |
| `with suppress(KeyError):` | Ignores that error |
| `with lock:` | Releases the lock |
| `with pytest.raises(ValueError):` | Checks that the error happened (Day 24) |

---

## Level 2: Intermediate: write your own

### The short way: `@contextmanager`
You write a generator with exactly **one** `yield`:
```python
from contextlib import contextmanager
@contextmanager
def section(title):
    print(f"[{title}")
    yield
    print("]")
```
```python
with section("intro"):
    print("text")
```
✅ You see `[intro`, `text`, `]`.
```
before yield   →  set-up
yield          →  your block runs here
after yield    →  clean-up
```
The `@` line is a **decorator**. Tomorrow you'll learn how it works. For now, just write it.

### Add `try`/`finally`!
The version above has a bug. If the block raises an error, the error appears **at the `yield`**, and the last line never runs.
```python
@contextmanager
def safe_section(title):
    print(f"[{title}")
    try:
        yield
    finally:
        print("]")
```
> 🧠 With `@contextmanager`, always put the `yield` inside `try`/`finally`, unless there is no clean-up.

### Hand something to the block
What you `yield` arrives after `as`:
```python
@contextmanager
def collector():
    items = []
    yield items
    print(f"{len(items)} items")
```
```python
with collector() as box:
    box.append("a")
    box.append("b")
```
✅ You see `2 items`.

### `suppress`
```python
from contextlib import suppress
with suppress(FileNotFoundError):
    Path("nope.txt").unlink()
```
Nothing happens, and that's the point. Name the error type as exactly as you can. Lines in the block **after** the error are skipped.

### Several at once
```python
with section("a"), section("b"):
    print("both")
```
They open from left to right and close in reverse order. For long lines, put them in brackets: `with (one() as a, two() as b):`.

---

## Level 3: Advanced: the class form

A context manager is any object with these two methods:
```python
class Door:
    def __enter__(self):
        print("open")
        return self
    def __exit__(self, exc_type, exc, tb):
        print("close, error:", exc_type)
```
```python
with Door():
    print("inside")
```
✅ You see `open`, `inside`, `close, error: None`.

| Method | Runs | Its return value |
|---|---|---|
| `__enter__` | At the start | Goes to the name after `as` |
| `__exit__` | At the end, always | True means "I handled the error, hide it" |

`__exit__` receives three arguments that describe the error: its type, the error object and the traceback. All three are
`None` if nothing went wrong.

### Hiding an error
If `__exit__` returns a true value, the error disappears. Return nothing (`None`), and it continues as normal.
In the `@contextmanager` form, you hide an error by catching it around the `yield`.

### Generator form or class form?
| Use | When |
|---|---|
| `@contextmanager` | Simple set-up and clean-up. Most cases |
| A class | It has other methods, holds state, or is used many times |

---

## Level 4: Expert: professional notes
- **When to swallow an error:** only when it's expected, you name its exact type, and the program is still correct without the
  failed step. Never swallow `Exception` in general.
- **If `__enter__` fails, `__exit__` doesn't run.** Set-up that fails halfway must clean up after itself.
- **`@contextmanager` objects work once.** To use one again, call the function again.
- **They're also decorators:** `@section("x")` above a function wraps every call in that block.
- **`contextlib.closing(x)`** calls `x.close()` for objects that don't support `with`.
- **`contextlib.chdir(path)`** changes the working directory for one block.
- **`contextlib.ExitStack`** handles a number of resources you don't know in advance (Day 54).
- **`async with`** is the version for async code (Day 32).
- **Type hint:** the generator function returns `Iterator[T]`, where `T` is what you yield.

---

## Pitfalls
- **Forgetting `try`/`finally` around `yield`.** Clean-up is skipped exactly when you need it most.
- **Two `yield`s that both run** raise `RuntimeError: generator didn't stop`.
- **Forgetting `return self` in `__enter__`.** Then the name after `as` is `None`.
- **Using the file after the block:** `ValueError: I/O operation on closed file`.
- **Returning `True` from `__exit__` by accident** hides every error.
- **Forgetting the brackets:** `with section:` instead of `with section("x"):` raises `TypeError`.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Use | `with open_thing() as x:` |
| Write (short) | `@contextmanager`, then set-up, `try: yield value`, `finally:` clean-up |
| Write (class) | `__enter__(self)` returns the object, `__exit__(self, exc_type, exc, tb)` |
| Ignore an error | `with suppress(FileNotFoundError):` |
| Several | `with a() as x, b() as y:` closes in reverse |
| Hide errors | `__exit__` returns `True` (rare) |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. Does a file object have `__enter__`? Check it with `hasattr`.
2. What does `with suppress(ValueError): int("x"); print("here")` print, with the two statements on separate lines?
3. What error do you get from `with 5: pass`?
4. In `with section("a"), section("b"):`, in which order are the `]` lines printed?
5. What does `help(contextlib.chdir)` say?

<details><summary>Answers</summary>

1. Yes: `hasattr(f, "__enter__")` is `True`.
2. Nothing. The block ends at the error.
3. A `TypeError` saying that `int` doesn't support the context manager protocol.
4. `b` closes first, then `a`.
5. It changes the working directory for the block, and restores it afterwards.
</details>

---

## Drills (write every line yourself, no copy-paste)

Create the folder `practice/day13/`. All the logic is yours.

### Drill 1: Beginner: `practice/day13/timer.py`
**Goal:** a timer you can put around any code.

Write `timer(label)` with `@contextmanager`. Use it on a `time.sleep(0.2)`, and on a block that raises a `ValueError`.
The output looks like this (your times may differ slightly):
```
sleep took 0.20 s
failing took 0.00 s
caught: broken
```
**Requirements:** the time is printed even when the block fails. The error isn't hidden: your main code catches it.

<details><summary>Hint 1</summary>`time.perf_counter()` gives a number in seconds. Call it before and after, and subtract.</details>
<details><summary>Hint 2</summary>If "failing took" doesn't appear, look at where your `yield` is.</details>
<details><summary>Hint 3</summary>The `try`/`except` that catches the `ValueError` goes around the whole `with` block, not inside `timer`.</details>

### Drill 2: Intermediate: `practice/day13/override.py`
**Goal:** change settings for a moment, then put them back.
```python
settings = {"debug": False, "port": 80}
```
Write `override(settings, **changes)`. Inside the block, the changes apply to the **same** dict. Afterwards everything is as before.
Print exactly:
```
inside: {'debug': True, 'port': 80, 'trace': True}
after:  {'debug': False, 'port': 80}
error:  {'debug': False, 'port': 80}
```
The first two lines use `debug=True, trace=True`. The third line is printed after a block that changed `port` and then raised an error.

**Requirements:** a key that didn't exist before must be gone afterwards. Other names for the same dict must see the restored values too.

<details><summary>Hint 1</summary>Remember the old state before you change anything. A copy is needed, not a second name (Day 03).</details>
<details><summary>Hint 2</summary>`settings = backup` inside the function only moves a local name. You must change the dict object itself.</details>
<details><summary>Hint 3</summary>Two dict methods restore it: one empties the dict, the other fills it from the backup.</details>

### Drill 3: Advanced: `practice/day13/transaction.py`
**Goal:** all changes, or none.
```python
accounts = {"ada": 100, "bob": 20}
```
Write a class `Transaction`. `with Transaction(accounts) as draft:` gives you a working copy. If the block succeeds, the changes are
written to `accounts`. If it raises, `accounts` stays untouched and the error continues.

Also write `transfer(draft, source, target, amount)`. It takes the money from the source **first**, then raises `ValueError` if the
balance is below zero, and only then adds it to the target.

Move 30 from ada to bob, then try to move 500. Print exactly:
```
after transfer: {'ada': 70, 'bob': 50}
failed: not enough money
after failure: {'ada': 70, 'bob': 50}
status: rolled back
```
The last line comes from an attribute `status` of the second `Transaction` object, which is `open`, `committed` or `rolled back`.

<details><summary>Hint 1</summary>`__exit__` can see whether there was an error: check its first argument.</details>
<details><summary>Hint 2</summary>To read `status` afterwards, create the object on its own line first: `second = Transaction(accounts)`, then `with second as draft:`.</details>
<details><summary>Hint 3</summary>`__enter__` returns the copy here, not `self`. Committing means writing the copy back into the original dict object.</details>

### Expert stretch goals (optional)
1. Write `atomic_write(path)` that gives you an open temporary file, and swaps it in only if the block succeeds (Day 09).
2. Write `capture_output()` that collects everything printed inside the block, using `io.StringIO`. Compare with `contextlib.redirect_stdout`.
3. Rewrite `Transaction` with `@contextmanager`. What gets easier, and what gets harder?

---

## Self-check (tick honestly before saying "done")
- [ ] I can say in one sentence what `with` guarantees.
- [ ] I can write a context manager with `@contextmanager` **without looking at this page**.
- [ ] I can explain why the `yield` belongs inside `try`/`finally`.
- [ ] I know what `__enter__` and `__exit__` do, and what returning `True` means.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)
