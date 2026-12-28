# Day 14: First-Class Functions, Closures & Decorators

**Time:** 3 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up and Level 1 |
| 2 | Level 2 and Drill 1 |
| 3 | Level 3, then Drill 2 if time allows |

**Today you will:**
- Treat functions as values: store them, pass them and return them.
- Build functions that remember something (closures).
- Write decorators, and understand every line of them.

This is the hardest topic of Phase 1. Go slowly. Everybody needs to read it twice.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–13, answer before opening)
1. In a definition, what do `*args` and `**kwargs` collect?
2. In a call, what do `f(*items)` and `f(**options)` do?
3. What does LEGB stand for?
4. What goes around the `yield` in a `@contextmanager` function?
5. What does `raise` without anything after it do in an `except` block?

<details><summary>Answers</summary>

1. Extra positional arguments into a tuple, and extra named ones into a dict.
2. Spread a list or a dict into separate arguments.
3. Local, Enclosing, Global, Built-in.
4. `try` / `finally`
5. Passes the same error on.
</details>

---

## Level 1: Beginner: functions are values

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **First-class** | Functions can be stored and passed around like any other value. |
| **Higher-order function** | A function that takes or returns a function. |
| **Closure** | A function that remembers names from the function it was created in. |
| **Decorator** | A function that takes a function and returns an improved one. |

### Step 1: A function without brackets is an object
```python
def shout(text):
    return text.upper()
loud = shout
```
| Type this | You should see |
|---|---|
| `loud("hi")` | `'HI'` |
| `loud is shout` | `True` |
| `shout.__name__` | `'shout'` |

> 🧠 `shout` is the function. `shout()` is the result of calling it. This difference is the key to the whole day.

### Step 2: Store functions in a dict
```python
actions = {"up": str.upper, "low": str.lower}
```
| Type this | You should see |
|---|---|
| `actions["up"]("Hi")` | `'HI'` |

This often replaces a long chain of `if`/`elif`.

### Step 3: Pass a function in
```python
def twice(func, value):
    return func(func(value))
```
| Type this | You should see |
|---|---|
| `twice(lambda n: n * 3, 2)` | `18` |

### Step 4: Return a function
```python
def make_adder(amount):
    def add(n):
        return n + amount
    return add
add5 = make_adder(5)
add10 = make_adder(10)
```
| Type this | You should see |
|---|---|
| `add5(1)` | `6` |
| `add10(1)` | `11` |

`make_adder` has already finished, but `add5` still remembers `amount = 5`. That's a **closure**.
Each call to `make_adder` creates a separate function with its own memory.

### Step 5: Look inside (just for fun)
| Type this | You should see |
|---|---|
| `add5.__closure__[0].cell_contents` | `5` |

---

## Level 2: Intermediate: your first decorator

### Step 1: Wrap a function by hand
We want a message before every call, without changing the function itself:
```python
def announce(func):
    def wrapper(*args, **kwargs):
        print(f"calling {func.__name__}")
        return func(*args, **kwargs)
    return wrapper
```
Read it from the outside in:
1. `announce` receives a function.
2. It creates a new function, `wrapper`, which remembers `func` (a closure).
3. `wrapper` accepts any arguments, prints, and calls the original with the same arguments.
4. `announce` returns `wrapper`, **without calling it**.

### Step 2: Use it
```python
def add(a, b):
    return a + b
add = announce(add)
```
Type `add(2, 3)`. ✅ You see `calling add`, then `5`.

### Step 3: The `@` is only a shortcut
```python
@announce
def mul(a, b):
    return a * b
```
`@announce` above `def mul` means exactly `mul = announce(mul)`. Nothing more.

### Step 4: Keep the function's identity with `wraps`
| Type this | You should see |
|---|---|
| `mul.__name__` | `'wrapper'` |

The name and docstring are lost. `functools.wraps` copies them over:
```python
from functools import wraps
def announce(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"calling {func.__name__}")
        return func(*args, **kwargs)
    return wrapper
```
```python
@announce
def div(a, b):
    return a / b
```
| Type this | You should see |
|---|---|
| `div.__name__` | `'div'` |

> 🧠 **Learn this shape by heart.** Nearly every decorator is these six lines with something added
> before or after the call. Always use `@wraps`, and always `return` the result.

### Changing what a closure remembers: `nonlocal`
```python
def make_counter():
    count = 0
    def step():
        nonlocal count
        count += 1
        return count
    return step
tick = make_counter()
```
| Type this | You should see |
|---|---|
| `tick()` | `1` |
| `tick()` | `2` |

Without `nonlocal`, `count += 1` would raise `UnboundLocalError` (Day 07).

---

## Level 3: Advanced: decorators with settings

### One more layer
`@repeat(3)` first **calls** `repeat(3)`. The result must be a decorator. So you need three levels:
```python
def repeat(times):                       # 1. takes the settings
    def decorator(func):                 # 2. takes the function
        @wraps(func)
        def wrapper(*args, **kwargs):    # 3. takes the call's arguments
            return [func(*args, **kwargs) for _ in range(times)]
        return wrapper
    return decorator
```
```python
@repeat(3)
def hello():
    return "hi"
```
| Type this | You should see |
|---|---|
| `hello()` | `['hi', 'hi', 'hi']` |

It's the same as `hello = repeat(3)(hello)`. Each level returns the next one.

### `cache`: remember results
```python
from functools import cache, lru_cache
@cache
def slow_square(n):
    print("working")
    return n * n
```
Type `slow_square(4)` twice. ✅ The first time you see `working` and `16`. The second time, only `16`.

| Decorator | Keeps |
|---|---|
| `@cache` | Every result, forever |
| `@lru_cache(maxsize=100)` | The 100 most recently used |

- The arguments must be hashable (Day 04), because they become dict keys.
- Cache only functions that always give the same result for the same input.
- `slow_square.cache_info()` shows hits and misses. `cache_clear()` empties it.

### Stacking
```python
@announce
@cache
def cube(n):
    return n ** 3
```
The one **closest to the function** is applied first: `cube = announce(cache(cube))`. Here every call is announced. In the
other order, only the calls that aren't cached yet would be.

### When does decorator code run?
The body of `announce` runs **once**, when the `def` is executed. The body of `wrapper` runs at **every call**. A decorator can
therefore also just register a function and return it unchanged. Web frameworks do this for routes (Day 35).

---

## Level 4: Expert: professional notes

### Type hints that keep the signature
```python
from collections.abc import Callable
def logged[**P, R](func: Callable[P, R]) -> Callable[P, R]:
    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        return func(*args, **kwargs)
    return wrapper
```
`P` stands for all the parameters and `R` for the return type. Your editor then still knows the decorated function's real
parameters.

### More notes
- **Late binding in closures:** a closure remembers the **name**, not the value. `[lambda: i for i in range(3)]` gives three functions
  that all return `2`. Fix it with `lambda i=i: i`.
- **`@cache` on a method** keeps every object alive, because `self` becomes part of the key. Be careful with long-running programs.
- **`func.__wrapped__`** is set by `wraps` and holds the original. It's handy in tests.
- **A class with `__call__`** can be a decorator too. Choose it when there is a lot of state.
- **Decorators hide behaviour.** Use them for things that are the same everywhere: logging, timing, retries, access checks.
  Don't hide business rules in them.
- **`functools.singledispatch`** picks a version of a function by the type of its first argument.

---

## Pitfalls
- **`return wrapper()`** instead of `return wrapper` calls it immediately.
- **Forgetting `return` in the wrapper** makes every decorated function return `None`.
- **`@repeat` without brackets**, when it needs settings: the function lands in `times`, and you get strange errors.
- **`@cache` on a function that returns a list:** everyone receives the same list. If one caller changes it, all see it (Day 03).
- **Forgetting `@wraps`** makes tracebacks and `help()` show `wrapper` everywhere.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Function as a value | `f` is the function, `f()` is its result |
| Decorator shape | `def deco(func):` → `@wraps(func)` → `def wrapper(*args, **kwargs):` → `return func(*args, **kwargs)` → `return wrapper` |
| `@deco` means | `f = deco(f)` |
| `@deco(x)` means | `f = deco(x)(f)` |
| Change an outer name | `nonlocal count` |
| Remember results | `@cache` `@lru_cache(maxsize=n)` |
| Stacking | closest to `def` is applied first |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. What does `[f(2) for f in (str, float, bool)]` give?
2. What does `div.__wrapped__(6, 3)` do differently from `div(6, 3)`?
3. What happens with `slow_square([1])`? Why?
4. What does `[f() for f in [lambda: i for i in range(3)]]` give?
5. What does `slow_square.cache_info()` show?

<details><summary>Answers</summary>

1. `['2', 2.0, True]`
2. It calls the original, so `calling div` isn't printed.
3. `TypeError: unhashable type: 'list'`. Arguments become dict keys.
4. `[2, 2, 2]`, because of late binding.
5. The number of hits and misses, the maximum size and the current size.
</details>

---

## Drills (write every line yourself, no copy-paste)

Create the folder `practice/day14/`. All the logic is yours.

### Drill 1: Beginner: `practice/day14/log_calls.py`
**Goal:** a decorator that shows each call and its result.

Write `log_calls` and use it on `add(a, b)` and `greet(name, *, polite=False)`. Print exactly:
```
add(2, 3) -> 5
add(2, b=10) -> 12
greet('Ada', polite=True) -> 'Good day, Ada'
name kept: add
```
The first three lines are printed by the decorator. `greet` without `polite` says `Hi, Ada`.

**Requirements:** the decorated functions still return their results. Text arguments appear with quotes.

<details><summary>Hint 1</summary>Start with the six-line shape. Save the result in a name before you return it, so you can print it.</details>
<details><summary>Hint 2</summary>`!r` gives the quotes. Build one list of texts from `args` and another from `kwargs.items()`.</details>
<details><summary>Hint 3</summary>Join both lists with `", "`. If "name kept" shows `wrapper`, one line is missing.</details>

### Drill 2: Intermediate: `practice/day14/retry.py`
**Goal:** try again when something fails for a moment.

Write `retry(times, errors, delay=0.0)`, used as `@retry(3, (ConnectionError,))`.
- It calls the function up to `times` times, and waits `delay` seconds between attempts.
- Only the given error types are retried. Any other error goes straight through.
- After the last failure, it raises that last error.

For testing, write a function that fails twice and then works, and one that always fails. Print exactly:
```
attempt 1 failed: no network
attempt 2 failed: no network
result: ok
attempt 1 failed: down
attempt 2 failed: down
gave up: down
```
The second function uses `@retry(2, (ConnectionError,))`.

<details><summary>Hint 1</summary>You need three levels: settings, function, call.</details>
<details><summary>Hint 2</summary>`except errors as error:` works when `errors` is a tuple of types. Inside, a plain `raise` passes the error on.</details>
<details><summary>Hint 3</summary>For the function that fails twice, a closure with `nonlocal` or an iterator over prepared results keeps track of the attempts.</details>

### Drill 3: Advanced: `practice/day14/commands.py`
**Goal:** a small command system, where a decorator registers each command.
1. `@command("greet")` stores the function in a dict under that name and returns it **unchanged**.
2. `run(line: str) -> str` splits the line. The first word is the command and the rest are its arguments, all as text.
3. An unknown command gives a helpful message with the sorted list of commands. A wrong number of arguments gives a message, not a traceback.

Register `greet` (one name) and `add` (any number of numbers). Print the results of four lines, exactly:
```
Hello, Ada!
6
Unknown command: fly. Try: add, greet
Wrong arguments for greet
```
The four lines are `greet Ada`, `add 1 2 3`, `fly` and `greet`.
`uv run mypy --strict practice/day14/commands.py` must report no problems.

<details><summary>Hint 1</summary>This decorator needs only two levels, because there is no wrapper.</details>
<details><summary>Hint 2</summary>The star at a call spreads the list of arguments. Which error does Python raise when the number is wrong?</details>
<details><summary>Hint 3</summary>That same `TypeError` could also come from a bug **inside** the command. `inspect.signature(func).bind(*args)` checks the arguments without calling anything.</details>

### Expert stretch goals (optional)
1. Write your own `cache` with a dict and a closure. Support named arguments too.
2. Make `log_calls` work both as `@log_calls` and as `@log_calls(prefix=">>")`.
3. Add full type hints to `retry`, using `**P` and `R`, until `mypy --strict` is happy.

---

## Self-check (tick honestly before saying "done")
- [ ] I can explain the difference between `f` and `f()`.
- [ ] I can explain what a closure remembers.
- [ ] I can write the six-line decorator **without looking at this page**.
- [ ] I can write out what `@deco(3)` means without the `@`.
- [ ] I know when `@cache` is a bad idea.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)
