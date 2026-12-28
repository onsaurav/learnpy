# Day 08: Exceptions

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1, and `else` and `finally` in Level 2 |
| 2 | Rest of Level 2, Drill 1, Level 3, then Drill 2 if time allows |

**Today you will:**
- Read an error message quickly and find the line that matters.
- Handle the errors you expect, and let the others through.
- Create your own error types with useful messages.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–07, answer before opening)
1. Why is `def f(items=[])` a bug? What do you write instead?
2. What does a function return if it has no `return`?
3. Which error does `{"a": 1}["b"]` raise?
4. Which error does `int("abc")` raise?
5. What does `f"{'hi '!r}"` show that `f"{'hi '}"` doesn't?

<details><summary>Answers</summary>

1. The list is created once and shared by all calls. Use `None` and create the list inside.
2. `None`
3. `KeyError`
4. `ValueError`
5. The quotes, so the trailing space becomes visible.
</details>

---

## Level 1: Beginner: reading and catching errors

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Exception** | An object that describes an error. |
| **Raise** | To signal an error. The normal flow stops there. |
| **Catch / handle** | To deal with an error in an `except` block, so the program can go on. |
| **Traceback** | The report Python prints when nobody handled the error. |

### Step 1: Read a traceback
In the REPL, type `int("abc")`. ✅ You see a few lines. The last one is:
```
ValueError: invalid literal for int() with base 10: 'abc'
```
> 🧠 **Read a traceback from the bottom up.** The last line says *what* went wrong. The lines above say *where*.
> Look for the lowest line that is in **your own** file.

### Step 2: Cause the common errors on purpose
Try each one and read the message:

| Code | Error |
|---|---|
| `int("x")` | `ValueError`: right type, bad value |
| `"a" + 1` | `TypeError`: wrong type |
| `[1][5]` | `IndexError`: no such position |
| `{}["a"]` | `KeyError`: no such key |
| `"a".foo` | `AttributeError`: no such method or attribute |
| `foo` | `NameError`: unknown name |
| `1 / 0` | `ZeroDivisionError` |
| `open("nope.txt")` | `FileNotFoundError` |

### Step 3: Catch one
```python
try:
    number = int("abc")
except ValueError:
    number = 0
```
✅ No error appears, and `number` is `0`.
Python tries the first block. If a `ValueError` happens there, it jumps to the `except` block.

### Step 4: Look at the error object
```python
try:
    int("abc")
except ValueError as error:
    print(f"Problem: {error}")
```
✅ You see `Problem: invalid literal for int() with base 10: 'abc'`.

### Step 5: Raise your own
```python
def set_age(age: int) -> int:
    if age < 0:
        raise ValueError(f"age can't be negative: {age}")
    return age
```
Type `set_age(-5)`. ✅ The last line is `ValueError: age can't be negative: -5`.
A good message says what is wrong **and** shows the bad value.

---

## Level 2: Intermediate: the full `try` statement

### All four blocks
```python
def parse(text: str) -> str:
    try:
        number = int(text)
    except ValueError:
        return "bad"
    else:
        return f"ok {number}"
    finally:
        print("done")
```
| Block | Runs when |
|---|---|
| `try` | Always. Keep it as short as possible |
| `except` | Only if that error happened |
| `else` | Only if **no** error happened |
| `finally` | Always, whatever happened. For clean-up |

Try `parse("5")` and `parse("x")`. ✅ Both print `done`.

### Several error types
- The same reaction for several: `except (KeyError, ValueError):`
- Different reactions: write several `except` blocks. Python uses the **first** that matches.

Errors form a family tree. `KeyError` and `IndexError` are both kinds of `LookupError`, and almost
everything is a kind of `Exception`. Catching a parent also catches its children, so put the specific one first.

| Type this | You should see |
|---|---|
| `issubclass(KeyError, LookupError)` | `True` |
| `issubclass(FileNotFoundError, OSError)` | `True` |

### EAFP: try it, then handle the error
Python code often just tries, instead of checking everything first. The name stands for
"easier to ask forgiveness than permission".

| Check first | Try it (EAFP) |
|---|---|
| `if text.isdigit(): n = int(text)` | `try: n = int(text)` with `except ValueError:` |

Checking `isdigit()` misses `"-5"` and `" 5 "`. Only `int` itself knows exactly what `int` accepts.

A simple `if` is still better when missing is normal, for example `d.get(key, 0)`.

### Ignore an error on purpose
```python
from contextlib import suppress
with suppress(KeyError):
    del {"a": 1}["b"]
```
It says clearly: "this error is fine". (More on `with` on Day 13.)

---

## Level 3: Advanced: your own exceptions

### Define a small family
```python
class ConfigError(Exception):
    """Something is wrong with the settings."""

class MissingKeyError(ConfigError):
    """A required setting is not there."""
```
The class body only needs a docstring. (Classes come properly on Day 17.)

Callers can now catch one kind, or `ConfigError` for all of them.

### Keep the original cause with `from`
```python
def read_port(text: str) -> int:
    try:
        return int(text)
    except ValueError as error:
        raise ConfigError(f"port must be a number, got {text!r}") from error
```
Type `read_port("80x")`. ✅ You see **both** errors, joined by:
```
The above exception was the direct cause of the following exception:
```
- `raise … from error` keeps the cause. It's stored in `__cause__`.
- `raise … from None` hides it, when it would only confuse.

### Pass the same error on
Inside an `except` block, a plain `raise` sends the same error onwards, unchanged. Use it when you only
wanted to log something:
```python
def load(text: str) -> int:
    try:
        return int(text)
    except ValueError:
        print("could not load")
        raise
```

### Add a note
`error.add_note("while reading line 7")` attaches extra text, which appears at the end of the traceback.

---

## Level 4: Expert: professional notes

### `ExceptionGroup`: several errors at once
Sometimes you want to report **all** problems, not only the first:
```python
def check_all() -> None:
    raise ExceptionGroup("2 problems", [ValueError("a"), TypeError("b")])
```
`except*` handles the parts by type. Several `except*` blocks can run for one group:
```python
try:
    check_all()
except* ValueError as group:
    print("values:", len(group.exceptions))
except* TypeError as group:
    print("types:", len(group.exceptions))
```
✅ You see `values: 1` and `types: 1`. You'll meet this again with `TaskGroup` (Day 33).

### More notes
- **Catch errors where you can do something about them.** If you can't, let them pass.
- **`except Exception`** belongs only at the outer edge of a program, and it should log the traceback.
- **Libraries** should have one base exception, so users can catch everything from that library.
- **`KeyboardInterrupt` and `SystemExit`** are not kinds of `Exception`. That way, Ctrl+C still works.
- **`assert`** is for tests and internal checks. It's removed when Python runs with `-O`, so never use it to check user input.

---

## Pitfalls
- **`except:` without a type** catches everything, even Ctrl+C. Always name the type.
- **`except Exception: pass`** hides real bugs. This is the worst habit in this list.
- **A long `try` block** may catch an error from a line you didn't think about.
- **`return` inside `finally`** swallows the error silently. Don't do it.
- **`except ValueError, TypeError:`** without brackets doesn't work in Python 3.13. Write `(ValueError, TypeError)`.
- **The name in `as error`** is deleted when the `except` block ends. Copy what you need to another name.
- **`str(KeyError("a"))`** is `'a'` with quotes included, so messages can look odd.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Handle | `try:` `except ValueError as error:` `else:` `finally:` |
| Several | `except (KeyError, ValueError):` |
| Signal | `raise ValueError(f"bad value: {x!r}")` |
| Keep the cause | `raise MyError("...") from error` |
| Pass on | `raise` alone |
| Own type | `class MyError(Exception):` |
| Ignore | `with suppress(KeyError):` |
| Groups | `ExceptionGroup("msg", [e1, e2])` `except* ValueError as group:` |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. What does `ValueError.__mro__` show? What does it tell you about the family tree?
2. What is `ValueError("a", 1).args`?
3. Which built-in error does `next(iter([]))` raise?
4. What does `float("nan")` do? And `float("abc")`?
5. Does `int("５")` (a full-width digit) raise an error?

<details><summary>Answers</summary>

1. `ValueError`, `Exception`, `BaseException`, `object`: its parents, in order.
2. `('a', 1)`
3. `StopIteration` (more on Day 12).
4. The first is valid and means "not a number". The second raises `ValueError`.
5. No, it gives `5`. `int` accepts digits from all of Unicode. That's one more reason to use EAFP.
</details>

---

## Drills (write every line yourself, no copy-paste)

Create the folder `practice/day08/`. You may type the sample **data** as shown. All the logic is yours.

### Drill 1: Beginner: `practice/day08/ages.py`
**Goal:** turn text into ages, with clear errors.
```python
values = ["42", " 7 ", "abc", "", "-5"]
```
Write `parse_age(text: str) -> int`. It raises `ValueError` with your own message for bad input.
The main code loops over the values and prints exactly:
```
'42' -> 42
' 7 ' -> 7
'abc' -> error: not a whole number: 'abc'
'' -> error: age is empty
'-5' -> error: age can't be negative: -5
```
**Requirements:** `parse_age` never prints. The loop has only **one** `except`.

<details><summary>Hint 1</summary>There are three different problems, so there are three places that `raise`.</details>
<details><summary>Hint 2</summary>For `'abc'`, catch the error from `int` and raise your own with a better message.</details>
<details><summary>Hint 3</summary>In the loop, `except ValueError as error` gives you the message through `{error}`. Use `!r` for the quotes.</details>

### Drill 2: Intermediate: `practice/day08/settings.py`
**Goal:** a settings parser with its own error family.
```python
good = "host=localhost\nport=8080\n# comment\n\ndebug=true"
missing = "host=localhost\ndebug=true"
bad_port = "host=a\nport=80x\ndebug=no"
bad_line = "host a"
```
Write `load(text: str) -> dict[str, str | int | bool]`. Required settings are `host`, `port` and `debug`.
Skip empty lines and lines starting with `#`. `debug` is true only for the text `true`.

Print exactly:
```
{'host': 'localhost', 'port': 8080, 'debug': True}
MissingKeyError: missing setting: port
BadValueError: port must be a number, got '80x' (cause: ValueError)
ConfigError: line 1: expected key=value, got 'host a'
```
**Requirements:** `MissingKeyError` and `BadValueError` are kinds of `ConfigError`. The main code catches only `ConfigError`.

<details><summary>Hint 1</summary>`partition("=")` tells you whether the `=` was there: the middle part is empty if not.</details>
<details><summary>Hint 2</summary>First collect everything as text in a dict. Then check the required keys. Convert last.</details>
<details><summary>Hint 3</summary>`type(error).__name__` gives the class name. The cause is in `error.__cause__`, and it's `None` if there wasn't one.</details>

### Drill 3: Advanced: `practice/day08/batch_errors.py`
**Goal:** report every bad row, not only the first.
1. `convert(text: str) -> int` raises `ValueError` for non-numbers and your own `RangeError` for numbers below 0.
   `RangeError` is **not** a kind of `ValueError`.
2. `convert_all(rows: list[str]) -> list[int]` converts everything. If any rows failed, it raises one
   `ExceptionGroup` with all the errors. Each error has a note with its row number.
3. The main code runs it on `["10", "20"]` and on `["10", "x", "-1", "20", "y"]`.

Print exactly:
```
Total: 30
Number errors: 2
  row 2
  row 5
Range errors: 1
  row 3
```

<details><summary>Hint 1</summary>Collect errors in a list inside the loop. Raise after the loop, only if the list isn't empty.</details>
<details><summary>Hint 2</summary>`add_note` stores texts in a list called `__notes__`.</details>
<details><summary>Hint 3</summary>Each `except*` block receives a smaller group. Loop over its `.exceptions`.</details>

### Expert stretch goals (optional)
1. Write `retry(action, times)` that calls a function until it works, and raises the last error if it never does.
2. Read `help("try")` in the REPL and find out what happens if `finally` itself raises an error.
3. Write a function that prints the whole chain of causes of an exception, following `__cause__`.

---

## Self-check (tick honestly before saying "done")
- [ ] I read tracebacks from the bottom up.
- [ ] I can write `try`/`except`/`else`/`finally` and say when each one runs.
- [ ] I can explain why `except Exception: pass` is bad.
- [ ] I can define my own exception and use `raise … from` **without looking at this page**.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)
