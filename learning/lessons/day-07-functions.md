# Day 07: Functions & Signatures

**Time:** 3 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up and Level 1 |
| 2 | Level 2 and Drill 1 |
| 3 | Level 3, then Drill 2 if time allows |

**Today you will:**
- Write functions with clear inputs, defaults and type hints.
- Accept any number of arguments with `*args` and `**kwargs`.
- Learn the most famous Python trap: the mutable default.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–06, answer before opening)
1. In `sorted(iterable, /, *, key=None, reverse=False)`, what do `/` and `*` mean?
2. Turn this into a comprehension: loop over `nums`, keep those above 5, double them.
3. What does `b = a` do when `a` is a list?
4. What does `next((x for x in items if x > 9), None)` do?
5. Which names in `{"a": 1} | {"a": 2}` win?

<details><summary>Answers</summary>

1. Before `/`: by position only. After `*`: by name only.
2. `[n * 2 for n in nums if n > 5]`
3. Gives the same list a second name. No copy.
4. Gives the first element above 9, or `None`.
5. The right side: `{'a': 2}`.
</details>

---

## Level 1: Beginner: writing a function

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Parameter** | The name in the function definition: `def greet(name)`. |
| **Argument** | The actual value you pass: `greet("Ada")`. |
| **Return value** | What the function hands back. |
| **Signature** | The first line of a function: its name, parameters and types. |
| **Scope** | The area of code where a name is known. |

### Step 1: Define and call
```python
def area(width: float, height: float) -> float:
    return width * height
```
| Type this | You should see |
|---|---|
| `area(3, 4)` | `12` |
| `area(height=4, width=3)` | `12` |

The second call passes arguments **by name**. The order then doesn't matter.

The `: float` and `-> float` parts are **type hints**. They tell readers and tools what you expect.
Python itself doesn't check them when the code runs.

### Step 2: No `return` means `None`
```python
def shout(text: str) -> None:
    print(text.upper())
```
| Type this | You should see |
|---|---|
| `shout("hi") is None` | `HI`, then `True` |

You see `HI`, and then `True`. The function **prints**, but it **returns** `None`.

> 🧠 `print` shows something to a person. `return` gives something to the program. Prefer `return`.

### Step 3: Default values
```python
def greet(name: str, greeting: str = "Hello") -> str:
    return f"{greeting}, {name}!"
```
| Type this | You should see |
|---|---|
| `greet("Ada")` | `'Hello, Ada!'` |
| `greet("Ada", "Hi")` | `'Hi, Ada!'` |
| `greet("Ada", greeting="Hey")` | `'Hey, Ada!'` |

Parameters with a default come after those without.

### Step 4: Return several values
```python
def low_high(nums: list[int]) -> tuple[int, int]:
    return min(nums), max(nums)
```
This returns one tuple. Unpack it (Day 03): `low, high = low_high([3, 1, 2])`.

### Step 5: Leave early
Handle the special case first, then return. This keeps the main code flat:
```python
def average(nums: list[float]) -> float:
    if not nums:
        return 0.0
    return sum(nums) / len(nums)
```
| Type this | You should see |
|---|---|
| `average([])` | `0.0` |
| `average([1, 2])` | `1.5` |

### Step 6: Document it
Put a **docstring** right under the `def` line: `"""Return the mean, or 0.0 for no numbers."""`.
`help(average)` then shows it.

---

## Level 2: Intermediate: flexible arguments

### `*args`: any number of positional arguments
```python
def total(*amounts: float) -> float:
    return sum(amounts)
```
| Type this | You should see |
|---|---|
| `total(1, 2, 3)` | `6` |
| `total()` | `0` |

Inside the function, `amounts` is a **tuple**.

### `**kwargs`: any number of named arguments
```python
def tag(name: str, **attrs: str) -> str:
    return name + "".join(f" {k}={v}" for k, v in attrs.items())
```
| Type this | You should see |
|---|---|
| `tag("img", src="a.png", alt="cat")` | `'img src=a.png alt=cat'` |

Inside the function, `attrs` is a **dict**.

### The star at the call does the opposite
In a call, `*` spreads out a list and `**` spreads out a dict:

| Type this | You should see |
|---|---|
| `total(*[1, 2, 3])` | `6` |
| `greet(**{"name": "Bo", "greeting": "Yo"})` | `'Yo, Bo!'` |

> 🧠 In a **definition**, stars collect. In a **call**, stars spread.

### Functions are values
You can pass a function around like any other object. You already did this with `key=len`.

A **lambda** is a small function written as an expression:

| Type this | You should see |
|---|---|
| `(lambda n: n * 2)(5)` | `10` |
| `sorted([-3, 1, 2], key=lambda n: -n)` | `[2, 1, -3]` |

Use lambdas only for short `key=` style arguments. If it deserves a name, write a `def`.

---

## Level 3: Advanced: rules that prevent bugs

### Force arguments by name with `*`
```python
def connect(host: str, *, timeout: float = 5.0, retry: bool = False) -> str:
    return f"{host} {timeout} {retry}"
```
`connect("db", 3.0)` raises `TypeError`. The caller must write `timeout=3.0`, which reads much better.
Always do this for `True`/`False` options.

Everything before a `/` can **only** be passed by position. That leaves you free to rename it later.

### The mutable default trap
```python
def add(item: str, basket: list[str] = []) -> list[str]:
    basket.append(item)
    return basket
```
| Type this | You should see |
|---|---|
| `add("a").copy()` | `['a']` |
| `add("b").copy()` | `['a', 'b']` |

The second call remembers the first! The default list is created **once**, when Python runs the `def` line.
All calls share it. The fix is to use `None`:
```python
def add_safe(item: str, basket: list[str] | None = None) -> list[str]:
    if basket is None:
        basket = []
    basket.append(item)
    return basket
```

### Where Python looks for a name: LEGB
| Order | Place | Meaning |
|---|---|---|
| 1 | **L**ocal | Inside this function |
| 2 | **E**nclosing | Inside the function around it, if any |
| 3 | **G**lobal | At the top level of the file |
| 4 | **B**uilt-in | `len`, `print`, `sum`… |

Assigning to a name anywhere in a function makes it **local for the whole function**:
```python
count = 0
def bump() -> None:
    count += 1
```
Calling `bump()` raises `UnboundLocalError`. Best fix: take the value as a parameter and return the new one.

### Arguments are passed as names, not copies
If a function changes a list it receives, the caller sees the change. That's aliasing (Day 03).
Either return a new object, or make it obvious in the function's name and return `None`.

---

## Level 4: Expert: professional notes
- **`global` and `nonlocal`** let you assign to an outer name. `nonlocal` reaches the enclosing function,
  and it's useful in closures (Day 14). Avoid `global`.
- **`functools.partial`** fixes some arguments in advance:
```python
from functools import partial
from_binary = partial(int, base=2)
```
| Type this | You should see |
|---|---|
| `from_binary("101")` | `5` |

- **Design tips for signatures:** few parameters, the most important first, options by name only.
  Accept general types (`Iterable[str]`), return specific ones (`list[str]`).
- **Two booleans in a signature** often mean it should be two functions.
- **Late binding:** functions made in a loop look up the loop name when they are **called**, so they
  all see its last value. `partial` or a default argument (`n=n`) fixes the value.
- **`inspect.signature(f)`** lets a program read a signature. Tools like FastAPI (Day 35) are built on this.

---

## Pitfalls
- **`def f(x, items=[])`**: use `None` instead. The same goes for `{}` and `set()`.
- **`key=my_func()`** calls the function. Pass `key=my_func`.
- **Using `list`, `sum`, `id` or `type` as your own names** hides the built-in ones.
- **Forgetting `return`** gives `None`, and the error shows up somewhere else.
- **`def f(when=datetime.now())`** is evaluated once, at definition. Every call gets the same time.
- **Calling `greet(greeting="Hi", "Ada")`** is a syntax error. Positional arguments come first.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Shape | `def name(a: int, b: str = "x") -> bool:` |
| Collect | `*args` → tuple, `**kwargs` → dict |
| Spread | `f(*items)` `f(**options)` |
| Name only | everything after `*` |
| Position only | everything before `/` |
| Safe default | `items: list[int] \| None = None`, then `if items is None:` |
| Lookup order | Local, Enclosing, Global, Built-in |
| Pre-fill | `partial(func, option=value)` |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. What does `add.__defaults__` show after a few calls to `add`?
2. In `help(print)`, which arguments must be passed by name?
3. What does `print("a", "b", sep="-", end="!")` print?
4. What does `greet.__annotations__` contain?
5. What error do you get from `area(3)`? What exactly does it tell you?

<details><summary>Answers</summary>

1. The shared default list, with everything you added. That's the trap, made visible.
2. `sep`, `end`, `file` and `flush`.
3. `a-b!`
4. A dict of the type hints.
5. `TypeError: area() missing 1 required positional argument: 'height'`. It names the missing argument.
</details>

---

## Drills (write every line yourself, no copy-paste)

Create the folder `practice/day07/`. All the logic is yours.

### Drill 1: Beginner: `practice/day07/price.py`
**Goal:** a price calculator with safe options.

Write `final_price(amount, *, discount=0.0, tax=0.08)` with type hints and a docstring.
The discount comes off first. Then tax is added. Both are fractions, so `0.1` means 10%.

Call it four times and print exactly:
```
Plain:      108.00
10% off:     97.20
No tax:     100.00
Both:        53.99
```
The first three use an amount of 100. "Both" is 59.99 with a 25% discount and 20% tax.

**Also try:** `final_price(100, 0.1)` must raise `TypeError`. Read the message.

<details><summary>Hint 1</summary>Taking off 10% is the same as multiplying by `1 - 0.1`. Adding 8% is multiplying by `1 + 0.08`.</details>
<details><summary>Hint 2</summary>The lone `*` in the signature is what makes the two options name-only.</details>
<details><summary>Hint 3</summary>The function returns the number, unrounded. The formatting (`:.2f`) belongs in the print line.</details>

### Drill 2: Intermediate: `practice/day07/invoice.py`
**Goal:** accept any number of amounts and any named fees.

Write `invoice(customer, *amounts, **fees) -> str`. It **returns** the text and prints nothing itself.
For `invoice("ada", 20, 35.5, shipping=5, gift_wrap=2.5)`, print exactly:
```
Invoice for ada
  Items (2):      55.50
  Shipping:        5.00
  Gift wrap:       2.50
  Total:          63.00
```
**Requirements:**
1. Fee names are turned into readable labels. `gift_wrap` becomes `Gift wrap`.
2. With no amounts at all, it still works and shows `Items (0):` with `0.00`.
3. Call it a second time by spreading a list and a dict that hold the same data. The result must be equal.

<details><summary>Hint 1</summary>`amounts` is a tuple and `fees` is a dict, so `len`, `sum` and `.items()` all work.</details>
<details><summary>Hint 2</summary>Two string methods make the label: one swaps the underscore, the other gives a capital first letter. See `dir(str)`.</details>
<details><summary>Hint 3</summary>Collect the lines in a list and join them with `"\n"` at the end. A small helper function for one aligned line avoids repeating the format.</details>

### Drill 3: Advanced: `practice/day07/text_pipeline.py`
**Goal:** build one function out of several.
1. `truncate(text: str, width: int) -> str` shortens the text, ending with `…` (you wrote this on Day 02).
2. `build_pipeline(*steps)` returns a **new function**. It takes a string and runs it through each step in order.
3. Build one pipeline from `str.strip`, `str.lower` and `truncate` with a width of 8. Use `partial` for `truncate`.

Print exactly:
```
'  Hello WORLD ' -> 'hello w…'
'  Hi ' -> 'hi'
no steps: 'same'
```
The last line uses a pipeline without any steps, on the text `same`.
`uv run mypy --strict practice/day07/text_pipeline.py` must report no problems.

<details><summary>Hint 1</summary>`str.strip` without brackets is a function that takes a string. All steps have the same shape: text in, text out.</details>
<details><summary>Hint 2</summary>Define a function inside `build_pipeline` and return it, without calling it. It can still see `steps` (the E in LEGB).</details>
<details><summary>Hint 3</summary>The type of a step is `Callable[[str], str]`, imported from `collections.abc`.</details>

### Expert stretch goals (optional)
1. Write `describe(func)` that prints each parameter's name, kind and default, using `inspect.signature`.
2. Make three functions in a loop that should return 0, 1 and 2. Show the late binding problem, then fix it two ways.
3. Write your own version of `partial`.

---

## Self-check (tick honestly before saying "done")
- [ ] I can explain the difference between `print` and `return`.
- [ ] I can write a function with name-only options **without looking at this page**.
- [ ] I can explain why `items=[]` as a default is a bug, and how to fix it.
- [ ] I know what `*` does in a definition, and what it does in a call.
- [ ] I can say what LEGB stands for.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)
