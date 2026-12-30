# Day 20: Type Hints & Static Checking (mypy / Pylance)

**Time:** 3 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up and Level 1 |
| 2 | Level 2 and Drill 1 |
| 3 | Level 3, then Drill 2 if time allows |

**Today you will:**
- Add type hints to functions, variables and classes.
- Run `mypy --strict` and read its messages without fear.
- Write generic code: one class or function that works for many types, safely.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–19, answer before opening)
1. Which dunder does `len(x)` call? And `x in y`?
2. When should `__eq__` return `NotImplemented`?
3. Does `@dataclass` check types at runtime?
4. What do `*args` and `**kwargs` collect?
5. What does `Callable` mean in plain words?

<details><summary>Answers</summary>

1. `__len__` and `__contains__`.
2. When it doesn't know how to compare with the other object's type.
3. No. Only mypy/Pylance check them, before running.
4. Extra positional arguments into a tuple, extra named ones into a dict.
5. "Something you can call", like a function.
</details>

---

## Level 1: Beginner: what type hints are

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Type hint / annotation** | A note saying which type a value should have: `name: str`. |
| **Static checker** | A tool (mypy, Pylance) that reads your code **without running it** and finds type mistakes. |
| **Runtime** | When the program actually runs. Python **ignores** type hints at runtime. |
| **Generic** | Code that works for many types while still keeping track of which one: `list[int]`. |

### Step 1: Hints on functions
```python
def greet(name: str, times: int = 1) -> str:
    return ", ".join([f"Hi {name}"] * times)
```
- `name: str` → the parameter should be a string.
- `-> str` → the function returns a string.
- `-> None` → returns nothing.

| Type this | You should see |
|---|---|
| `greet("Ada", 2)` | `'Hi Ada, Hi Ada'` |
| `greet(5)` | **works at runtime** (with odd output). Python doesn't check! |
| `greet.__annotations__` | `{'name': <class 'str'>, 'times': <class 'int'>, 'return': <class 'str'>}` |

> 🧠 Type hints are **for tools and readers**, not for Python. They catch bugs before you run anything.

### Step 2: Run mypy
Create `practice/day20/hints_demo.py` with `greet` above and one wrong call `greet(5)`. Then:
```powershell
uv run mypy --strict practice/day20/hints_demo.py
```
✅ You should see something like:
```
hints_demo.py:4: error: Argument 1 to "greet" has incompatible type "int"; expected "str"  [arg-type]
Found 1 error in 1 file (checked 1 source file)
```
Read it as: **file : line : what's wrong : [error code]**. Pylance shows the same problem as a red squiggle in VS Code.

### Step 3: Built-in generics
| Hint | Meaning |
|---|---|
| `list[str]` | A list of strings |
| `dict[str, int]` | A dict with string keys and int values |
| `set[int]` | A set of ints |
| `tuple[str, int]` | Exactly 2 items: a str, then an int |
| `tuple[int, ...]` | Any number of ints |

### Step 4: "Or" and "maybe nothing"
```python
def find_user(user_id: int) -> str | None:
    users = {1: "Ada"}
    return users.get(user_id)
```
`str | None` means "a string, or `None`". mypy then **forces** you to handle `None`:
```python
name = find_user(2)
print(name.upper())        # mypy: Item "None" of "str | None" has no attribute "upper"
if name is not None:
    print(name.upper())    # fine: mypy knows it's a str inside this if
```
That's called **narrowing**: after a check, mypy knows the type is narrower.

---

## Level 2: Intermediate: everyday typing

### Variables
Usually you don't annotate variables. mypy **infers** them: `count = 0` is an `int`.
Annotate when it can't guess, mostly empty containers:
```python
names: list[str] = []
scores: dict[str, float] = {}
```

### Functions as values: `Callable`
```python
from collections.abc import Callable

def apply(func: Callable[[int, int], int], a: int, b: int) -> int:
    return func(a, b)
```
`Callable[[int, int], int]` = "takes two ints, returns an int".

### Accept broad, return specific
```python
from collections.abc import Iterable, Sequence, Mapping

def total(prices: Iterable[float]) -> float:
    return sum(prices)
```
`Iterable[float]` accepts a list, tuple, set, generator… anything you can loop over. Prefer these abstract types for
parameters, and concrete ones (`list[...]`) for return values.

| Use for parameters | When you only need to… |
|---|---|
| `Iterable[T]` | loop once |
| `Sequence[T]` | index, `len`, loop many times (list, tuple, str) |
| `Mapping[K, V]` | read a dict-like object |

### Type aliases
```python
type Row = dict[str, str]          # Python 3.12+ syntax
def clean(rows: list[Row]) -> list[Row]: ...
```
A short name for a long type. (Older code writes `Row: TypeAlias = dict[str, str]`.)

### `Any`: the escape hatch
`Any` turns checking off for that value. `json.loads` returns `Any`. Convert such values into real types
as soon as possible (Pydantic, Day 23). In `--strict` mode, mypy warns about many uses of `Any`.

### Dicts with fixed keys: `TypedDict`
```python
from typing import TypedDict

class Event(TypedDict):
    kind: str
    amount: float
```
`e: Event = {"kind": "pay", "amount": 9.5}` is checked: missing or extra keys are errors.
At runtime it's still a normal dict.

---

## Level 3: Advanced: generics

### Generic functions (Python 3.12+ syntax)
```python
def first[T](items: Sequence[T]) -> T | None:
    return items[0] if items else None
```
`[T]` after the name declares a **type variable**. If you pass `list[str]`, mypy knows the result is `str | None`.
If you pass `list[int]`, it's `int | None`.

### Generic classes
```python
class Box[T]:
    def __init__(self, item: T) -> None:
        self.item = item
    def get(self) -> T:
        return self.item
```
`Box(5).get()` is an `int`. `Box("a").get()` is a `str`. Two type variables: `class Cache[K, V]:`.

### Bounded type variables
```python
def longest[T: (str, list[int])](a: T, b: T) -> T: ...   # T is exactly str or list[int]
def biggest[T: float](items: list[T]) -> T: ...          # T must be float or a subtype (int counts)
```

### `reveal_type`: ask mypy what it thinks
```python
reveal_type(first(["a", "b"]))   # mypy prints: Revealed type is "builtins.str | None"
```
Use it while learning, then delete it. It's the type-checking version of `print`.

### Strict mode: what `--strict` adds
- Every function must be fully annotated (`def f(x):` is an error).
- No implicit `Any`.
- Warnings for unused `# type: ignore` comments.
Put it in `pyproject.toml` so you don't have to type it:
```toml
[tool.mypy]
strict = true
```

---

## Level 4: Expert: professional notes
- **`typing.Protocol`** describes "anything with these methods", without inheritance. That's tomorrow (Day 21).
- **`@overload`** describes a function whose return type depends on its arguments (like `dict.get` with and without a default).
- **`Literal["r", "w"]`** restricts a value to exact constants (Day 22).
- **`Final`** marks a name that must never be reassigned. **`ClassVar`** marks a class attribute inside a dataclass.
- **`Self`** (from `typing`) is the return type for methods that return their own class.
- **`ParamSpec`** (`[**P, R]`) keeps a decorated function's signature (Day 14, Level 4).
- **`cast(T, value)`** tells mypy "trust me". It does nothing at runtime, so use it rarely and prefer a real check.
- **`# type: ignore[code]`**: always include the error code, so you only silence that one problem.
- **Gradual typing:** you can add hints file by file. Start strict for new code.
- **Variance:** `list[int]` is **not** a `list[float]` (a list you can write to), but `Sequence[int]` **is** a `Sequence[float]`.
  This is why read-only abstract types are better parameter types.

---

## Pitfalls
- **`def f(x: list = [])`**: the mutable default trap is still a trap with hints (Day 07). Use `x: list[int] | None = None`.
- **`Optional[str]` vs `str | None`**: same meaning. Use `str | None` in new code.
- **Forgetting `-> None`** in strict mode → `Function is missing a return type annotation`.
- **Annotating with the wrong case:** `List[str]` from `typing` is old. Use `list[str]`.
- **Trusting hints at runtime.** They are not checks. Data from outside needs validation (Day 23).

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Functions | `def f(name: str, n: int = 1) -> str:` · `-> None` |
| Containers | `list[str]` `dict[str, int]` `set[int]` `tuple[str, int]` `tuple[int, ...]` |
| Maybe | `str \| None` → narrow with `if x is not None:` |
| Parameters | `Iterable[T]` `Sequence[T]` `Mapping[K, V]` (from `collections.abc`) |
| Functions as values | `Callable[[int, int], int]` |
| Generics | `def first[T](items: Sequence[T]) -> T:` · `class Box[T]:` |
| Aliases | `type Row = dict[str, str]` |
| Check | `uv run mypy --strict file.py` · `reveal_type(x)` |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. What does `def f(x: int): return x` then `f("a")` do at runtime?
2. What is `type(list[int])`?
3. Is `isinstance([1], list[int])` allowed?
4. What does `typing.get_type_hints(greet)` return?
5. What does `type Row = dict[str, str]` then `Row.__value__` show?

<details><summary>Answers</summary>

1. Returns `'a'`. No runtime checking.
2. `<class 'types.GenericAlias'>`.
3. No: `TypeError: isinstance() argument 2 cannot be a parameterized generic`. Hints are not for runtime checks.
4. The same dict as `__annotations__`, with text hints resolved to real types.
5. `dict[str, str]`.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/day20/`. All the logic is yours.

### Drill 1: Beginner: `practice/day20/annotate.py`
**Goal:** add hints to untyped code until `mypy --strict` is happy.

Type in these untyped functions (this is the **input**, not a solution), then add hints to every one:
```python
def average(numbers):
    return sum(numbers) / len(numbers) if numbers else None

def count_words(text):
    counts = {}
    for word in text.lower().split():
        counts[word] = counts.get(word, 0) + 1
    return counts

def top(counts, n=3):
    return sorted(counts.items(), key=lambda pair: pair[1], reverse=True)[:n]

def report(text, formatter):
    return [formatter(word, n) for word, n in top(count_words(text))]
```
Then call them at the bottom and print the results. Done when
`uv run mypy --strict practice/day20/annotate.py` prints `Success`.

<details><summary>Hint 1</summary>`average` can return `None`. What does that mean for its return type?</details>
<details><summary>Hint 2</summary>`counts = {}` needs an annotation, because mypy can't guess an empty dict.</details>
<details><summary>Hint 3</summary>`formatter` is a function taking a `str` and an `int`, returning a `str`. That's a `Callable[...]`.</details>

### Drill 2: Intermediate: `practice/day20/cache.py`
**Goal:** a generic cache class that mypy fully understands.

`Cache[K, V]` with a maximum size:
1. `put(key, value)`, `get(key) -> V | None`, `__len__`, `__contains__`.
2. When full, `put` removes the **oldest** entry.
3. `get_or_load(key, loader: Callable[[K], V]) -> V`: returns the cached value, or calls `loader`, stores and returns the result.

Prove the types with `reveal_type` (then remove those lines):
- `Cache[str, int]` → `get` returns `int | None`.
- Putting a `str` value into a `Cache[str, int]` is a mypy error. Write it, see the error, then delete it.

<details><summary>Hint 1</summary>A normal `dict` keeps insertion order (Day 04). The first key is the oldest: `next(iter(d))`.</details>
<details><summary>Hint 2</summary>`class Cache[K, V]:` and `self._data: dict[K, V] = {}`.</details>
<details><summary>Hint 3</summary>`get` must return `None` for missing keys: `self._data.get(key)` already does that.</details>

### Drill 3: Advanced: `practice/day20/typed_events.py`
**Goal:** a typed event system.

1. `TypedDict`s for three events: `Signup(kind, email)`, `Payment(kind, amount, currency)`, `Refund(kind, amount, reason)`.
   `type Event = Signup | Payment | Refund`.
2. A registry `dict[str, list[Callable[[Event], None]]]` and a decorator `on(kind)` that registers a handler (Day 14).
3. `emit(event: Event) -> int` calls every handler for that kind and returns how many ran.
4. Two generic helpers: `group_by[T, K](items: Iterable[T], key: Callable[[T], K]) -> dict[K, list[T]]` and `first[T]`.

`mypy --strict` must pass with no `Any` and no `# type: ignore`.

<details><summary>Hint 1</summary>The decorator returns the handler unchanged. Its type is `Callable[[Callable[[Event], None]], Callable[[Event], None]]`. A type alias makes this readable.</details>
<details><summary>Hint 2</summary>`event["kind"]` is a `str` in all three, so mypy accepts it on the union.</details>
<details><summary>Hint 3</summary>`group_by` builds a `dict[K, list[T]]`. `setdefault(k, []).append(item)` from Day 04 works and type-checks.</details>

### Expert stretch goals (optional)
1. Add `@overload` to `get` so `get(key)` returns `V | None` but `get(key, default)` returns `V`.
2. Change `Event`'s `kind` fields to `Literal["signup"]` etc., and use `if event["kind"] == "payment":` to narrow to `Payment`.
3. Turn on `[tool.mypy] strict = true` in `pyproject.toml` and run `uv run mypy practice/day17 practice/day18 practice/day19`. Fix what it finds.

---

## Self-check (tick honestly before saying "done")
- [ ] I can annotate a function with defaults, optional values and containers **without looking at this page**.
- [ ] I can read a mypy error and find the line and the reason.
- [ ] I know what narrowing is and how `if x is not None:` helps.
- [ ] I can write a generic function and a generic class.
- [ ] I know that hints are not checked at runtime.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 21: Protocols, ABCs and composition](day-21-protocols-abcs.md)
