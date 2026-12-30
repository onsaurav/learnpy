# Day 19: The Data Model (Dunder Methods)

**Time:** 3 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up and Level 1 |
| 2 | Level 2 and Drill 1 |
| 3 | Level 3, then Drill 2 if time allows |

**Today you will:**
- Make your objects print nicely, compare, and add with `+`.
- Make your own container work with `len()`, `for`, `[]` and `in`.
- Understand that every Python operator is just a method call.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–18, answer before opening)
1. Which three methods does `@dataclass` generate by default?
2. How do you give a dataclass a list field?
3. What does `replace(obj, x=1)` return?
4. What does `iter(obj)` and then `next(...)` do (Day 12)?
5. What must a dict key be (Day 04)?

<details><summary>Answers</summary>

1. `__init__`, `__repr__`, `__eq__`.
2. `field(default_factory=list)`.
3. A **new** object with `x` changed. The old one is unchanged.
4. `iter` gets an iterator, `next` gets the next item, and `StopIteration` means it's finished.
5. Hashable.
</details>

---

## Level 1: Beginner: operators are method calls

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Dunder** | "Double underscore": names like `__len__`. Python calls them for you. |
| **Data model** | The rules that map Python syntax (`len(x)`, `a + b`, `x[0]`) to dunder methods. |
| **Protocol** | A set of dunders that together give a behaviour, e.g. "iterable" = `__iter__`. |

### Step 1: See it with built-in types
| Type this | You should see |
|---|---|
| `(5).__add__(3)` | `8` (that's what `5 + 3` does) |
| `"abc".__len__()` | `3` (that's what `len("abc")` does) |
| `[10, 20].__getitem__(1)` | `20` (that's what `[10, 20][1]` does) |
| `[1, 2].__contains__(2)` | `True` (that's what `2 in [1, 2]` does) |

> 🧠 You never call dunders directly. You write them, and Python calls them when you use normal syntax.

### Step 2: `__repr__` and `__str__`
```python
class Temperature:
    def __init__(self, celsius):
        self.celsius = celsius
    def __repr__(self):
        return f"Temperature({self.celsius!r})"
    def __str__(self):
        return f"{self.celsius:.1f}°C"
```
| Type this | You should see |
|---|---|
| `t = Temperature(21.456)` | nothing |
| `t` (REPL shows the repr) | `Temperature(21.456)` |
| `print(t)` | `21.5°C` |
| `f"{t}"` / `f"{t!r}"` | `'21.5°C'` / `'Temperature(21.456)'` |
| `[t]` (lists use repr) | `[Temperature(21.456)]` |

| Method | For | Rule |
|---|---|---|
| `__repr__` | Developers: REPL, logs, debugging | Unambiguous. Ideally looks like code that recreates the object |
| `__str__` | Users: `print()`, f-strings | Readable. Falls back to `__repr__` if missing |

Always write `__repr__`. Write `__str__` only if users see the object.

### Step 3: `__eq__`
```python
    def __eq__(self, other):
        if not isinstance(other, Temperature):
            return NotImplemented
        return self.celsius == other.celsius
```
| Type this | You should see |
|---|---|
| `Temperature(20) == Temperature(20)` | `True` |
| `Temperature(20) == 20` | `False` |

`return NotImplemented` (a special value, not an error) means "I don't know how to compare with that".
Python then tries the other side, and finally falls back to `False`.

### Step 4: Truthiness with `__bool__`
```python
    def __bool__(self):
        return self.celsius != 0
```
Now `if Temperature(0):` is falsy. Without `__bool__`, Python uses `__len__`, and without both, every object is truthy (Day 05).

---

## Level 2: Intermediate: your own container

### Step 1: `__len__`, `__getitem__`, `__iter__`, `__contains__`
```python
class Playlist:
    def __init__(self, songs):
        self._songs = list(songs)
    def __len__(self):
        return len(self._songs)
    def __getitem__(self, index):
        return self._songs[index]
    def __iter__(self):
        return iter(self._songs)
    def __contains__(self, song):
        return song in self._songs
```
| Type this | You should see |
|---|---|
| `p = Playlist(["a", "b", "c"])` | nothing |
| `len(p)` | `3` |
| `p[0]` / `p[-1]` | `'a'` / `'c'` |
| `p[0:2]` | `['a', 'b']` |
| `"b" in p` | `True` |
| `[s.upper() for s in p]` | `['A', 'B', 'C']` |
| `sorted(p, reverse=True)` | `['c', 'b', 'a']` |

Four small methods, and your class works with `len`, indexing, slicing, `in`, `for`, comprehensions and `sorted`.
This pattern, a class that holds a list and **passes the work on to it**, is called delegation.

### Step 2: Slicing gives a list. Usually you want your own type back
`p[0:2]` passes a `slice` object as `index`. You can check for it:
```python
    def __getitem__(self, index):
        if isinstance(index, slice):
            return Playlist(self._songs[index])
        return self._songs[index]
```
Now `p[0:2]` is a `Playlist`. Try `slice(0, 2)` and `p[slice(0, 2)]` in the REPL to see the slice object.

### Step 3: `__iter__` as a generator
Instead of `return iter(self._songs)`, you can write a generator (Day 12):
```python
    def __iter__(self):
        for song in self._songs:
            yield song
```
This is handy when iterating needs logic, e.g. skipping hidden items.

### Step 4: Arithmetic: `__add__`
```python
class Money:
    def __init__(self, cents, currency):
        self.cents, self.currency = cents, currency
    def __add__(self, other):
        if not isinstance(other, Money) or other.currency != self.currency:
            return NotImplemented
        return Money(self.cents + other.cents, self.currency)
```
`Money(100, "EUR") + Money(50, "EUR")` works. `Money(100, "EUR") + 5` raises `TypeError: unsupported operand type(s)`.

| Syntax | Method | Syntax | Method |
|---|---|---|---|
| `a + b` | `__add__` | `a < b` | `__lt__` |
| `a - b` | `__sub__` | `a <= b` | `__le__` |
| `a * b` | `__mul__` | `a == b` | `__eq__` |
| `a / b` | `__truediv__` | `abs(a)` | `__abs__` |
| `-a` | `__neg__` | `a += b` | `__iadd__` (falls back to `__add__`) |

---

## Level 3: Advanced: hashing, ordering, reflected operators

### `__eq__` and `__hash__` belong together
| Type this | You should see |
|---|---|
| `{Temperature(20)}` | `TypeError: unhashable type: 'Temperature'` |

When you write `__eq__`, Python sets `__hash__ = None`. That protects sets and dicts: equal objects **must** have
equal hashes. If your object never changes, add:
```python
    def __hash__(self):
        return hash(self.celsius)
```
Hash only the fields that `__eq__` uses, and only if they never change.

### Ordering with `functools.total_ordering`
Writing `__lt__`, `__le__`, `__gt__` and `__ge__` is boring. Write `__eq__` and **one** of them:
```python
from functools import total_ordering

@total_ordering
class Version:
    def __init__(self, major, minor):
        self.major, self.minor = major, minor
    def __eq__(self, other):
        return (self.major, self.minor) == (other.major, other.minor)
    def __lt__(self, other):
        return (self.major, self.minor) < (other.major, other.minor)
```
`total_ordering` fills in the rest. Comparing tuples (Day 03) does all the hard work.

### Reflected operators: `5 + money`
`5 + m` first tries `int.__add__(5, m)`, which returns `NotImplemented`. Then Python tries `m.__radd__(5)`.
That's why `sum(list_of_money)` fails: `sum` starts with `0 + first_item`. Fix it by handling `0` in `__radd__`,
or call `sum(items, start=Money(0, "EUR"))`.

### `__call__`: objects you can call
```python
class Multiplier:
    def __init__(self, factor):
        self.factor = factor
    def __call__(self, value):
        return value * self.factor
```
`double = Multiplier(2)` then `double(21)` → `42`. That's how a class can act as a function or decorator (Day 14).

---

## Level 4: Expert: professional notes
- **`collections.abc`** gives you base classes that fill in methods for you. Inherit from `Sequence` and write only
  `__len__` and `__getitem__`: you get `__iter__`, `__contains__`, `index`, `count` and `reversed` for free.
  `MutableMapping` does the same for dict-like classes.
- **Dunders are looked up on the type, not the object.** Setting `obj.__len__ = ...` on an instance does nothing for `len(obj)`.
- **`__getattr__`** runs only when normal lookup fails. Handy for proxies and wrappers; easy to abuse.
- **`__format__`** lets `f"{obj:spec}"` accept your own format codes (`datetime` uses it for `%Y`).
- **`__enter__` / `__exit__`** (Day 13) and `__iter__` / `__next__` (Day 12) are the same idea: syntax backed by dunders.
- **Return `NotImplemented`, never raise `NotImplementedError`** from binary operators. The first lets Python try the other side.
- `__repr__` in an f-string: `f"{obj=}"` uses the repr (Day 02).

---

## Pitfalls
- **`__repr__` returning something that isn't a `str`** → `TypeError: __repr__ returned non-string`.
- **`__eq__` without `__hash__`** makes objects unhashable. Intentional for mutable objects, surprising otherwise.
- **`__len__` returning a negative number or a float** → `ValueError` / `TypeError`.
- **Making `__iter__` return `self` without `__next__`** → `TypeError: iter() returned non-iterator`.
- **Raising instead of returning `NotImplemented`** in `__eq__` breaks comparisons with other types.

---

## Cheat sheet (review this tomorrow morning)
| Syntax | Dunder |
|---|---|
| REPL, `repr()` / `print()`, `str()` | `__repr__` / `__str__` |
| `len(x)` · `bool(x)` | `__len__` · `__bool__` |
| `x[i]`, `x[a:b]` | `__getitem__` (receives an int or a `slice`) |
| `for v in x` · `v in x` | `__iter__` · `__contains__` |
| `==` · `<` | `__eq__` · `__lt__` (+ `@total_ordering`) |
| `{x}`, dict key | `__hash__` (equal objects → equal hash) |
| `a + b` · `5 + a` | `__add__` · `__radd__` |
| `x(...)` | `__call__` |
| Can't handle it | `return NotImplemented` |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. What does `dir(int)` show that matches the table above?
2. Without `__iter__`, does `for s in p:` still work if `__getitem__` exists? Try it.
3. What does `reversed(p)` need? Try it with and without `__len__`.
4. What is `NotImplemented`? Try `type(NotImplemented)` and `bool(NotImplemented)`.
5. What does `hash((1, 2)) == hash((1, 2))` give? And for two equal lists?

<details><summary>Answers</summary>

1. `__add__`, `__sub__`, `__lt__`, `__eq__`, `__hash__`, `__bool__`, and many more.
2. Yes: Python falls back to calling `__getitem__(0)`, `(1)`, … until `IndexError`. An old protocol, still supported.
3. `__reversed__`, or both `__len__` and `__getitem__`.
4. A special singleton of type `NotImplementedType`. Using it as a bool gives a `DeprecationWarning` in 3.13 (an error in newer versions), so never test it with `if`.
5. `True` for tuples. Lists raise `TypeError: unhashable type: 'list'`.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/day19/`. All the logic is yours.

### Drill 1: Beginner: `practice/day19/vector.py`
**Goal:** a 2D vector that behaves like a number.

`Vector(x, y)` with `__repr__`, `__str__`, `__eq__`, `__add__`, `__sub__`, `__mul__` (by a number),
`__abs__` (length) and `__bool__` (false only for `(0, 0)`).

Print exactly:
```
Vector(3, 4)
(3, 4)
length: 5.0
Vector(4, 6)
Vector(6, 8)
True
False
```
for: `v = Vector(3, 4)`, `repr(v)`, `print(v)`, `abs(v)`, `v + Vector(1, 2)`, `v * 2`,
`v == Vector(3, 4)`, `bool(Vector(0, 0))`.

<details><summary>Hint 1</summary>`math.hypot(x, y)` gives the length.</details>
<details><summary>Hint 2</summary>`__mul__` receives a number. Return `NotImplemented` if it isn't an `int` or `float`.</details>
<details><summary>Hint 3</summary>To make `2 * v` work too, add `__rmul__` that calls `__mul__`.</details>

### Drill 2: Intermediate: `practice/day19/task_queue.py`
**Goal:** a task queue container that works with all the normal syntax.

`TaskQueue` holds `Task(name, priority)` dataclasses (Day 18), always sorted by priority (1 is the highest).
1. `push(task)` keeps the order. `pop()` removes and returns the most important task.
2. `len(q)`, `q[0]`, `q[1:3]` (returns a **TaskQueue**), `"deploy" in q` (by **name**), and `for task in q`.
3. `bool(q)` is false when empty. A `__repr__` like `TaskQueue(3 tasks)`.

Show every feature with prints. The output is yours to design, but every feature must appear.

<details><summary>Hint 1</summary>Keep a normal list inside. After `push`, sort it with `key=lambda t: t.priority`.</details>
<details><summary>Hint 2</summary>`__contains__` gets a string. Use `any(...)` with a generator (Day 05).</details>
<details><summary>Hint 3</summary>For the slice, build a new empty `TaskQueue` and push the sliced tasks into it, or add a `@classmethod`.</details>

### Drill 3: Advanced: `practice/day19/version.py`
**Goal:** a version number you can sort, compare and use in sets.

`Version.parse("1.10.2")` → `Version(1, 10, 2)`.
1. Compare correctly: `1.2.0 < 1.10.0` (numbers, not text). Use `@total_ordering`.
2. Equal versions have equal hashes, so `set` removes duplicates. Versions are immutable.
3. `str(v)` → `"1.10.2"`. `v.bump("minor")` returns a new version: `1.11.0`.
4. Compare with a string: `Version.parse("1.2.0") == "1.2.0"` should be `True`.

Sort `["1.10.0", "1.2.0", "1.2.10", "1.2.9", "0.9.9", "1.2.0"]` without duplicates:
```
0.9.9, 1.2.0, 1.2.9, 1.2.10, 1.10.0
```

<details><summary>Hint 1</summary>Store the parts as a tuple. Tuples already compare and hash correctly.</details>
<details><summary>Hint 2</summary>In `__eq__` and `__lt__`, if `other` is a `str`, parse it first.</details>
<details><summary>Hint 3</summary>A frozen dataclass with `order=True` almost solves it. Why "almost"? Think about the string comparison.</details>

### Expert stretch goals (optional)
1. Rewrite `TaskQueue` on top of `collections.abc.Sequence` and see which methods you get for free.
2. Give `Money` a `__format__` so `f"{m:short}"` prints `€5` and `f"{m:long}"` prints `5.00 EUR`.
3. Make `sum(list_of_vectors)` work without `start=`.

---

## Self-check (tick honestly before saying "done")
- [ ] I can explain the difference between `__repr__` and `__str__`.
- [ ] I can write a container with `__len__`, `__getitem__`, `__iter__`, `__contains__` **without looking at this page**.
- [ ] I know why `__eq__` affects `__hash__`.
- [ ] I know when to `return NotImplemented`.
- [ ] I can use `@total_ordering`.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 20: Type hints and static checking](day-20-type-hints.md)
