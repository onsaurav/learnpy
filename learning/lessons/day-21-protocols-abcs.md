# Day 21: Duck Typing, Protocols, ABCs & Composition

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2 |
| 2 | Level 3, Drill 1, then Drill 2 if time allows |

**Today you will:**
- Understand duck typing: "if it has the method, it fits".
- Describe "anything with these methods" with `typing.Protocol`, so mypy can check it.
- Know when an abstract base class (ABC) is the better choice.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–20, answer before opening)
1. What does `Iterable[float]` accept as a parameter type?
2. How do you write a generic function that returns the same type it receives?
3. What does `str | None` force you to do before calling `.upper()`?
4. What is composition ("has a") vs inheritance ("is a")?
5. Which dunders make a class work with `for` and `len()`?

<details><summary>Answers</summary>

1. Anything you can loop over that gives floats: list, tuple, set, generator…
2. `def f[T](x: T) -> T:`
3. Narrow it: `if name is not None:`.
4. Composition puts objects inside other objects. Inheritance makes a class a special kind of another.
5. `__iter__` and `__len__`.
</details>

---

## Level 1: Beginner: duck typing

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Duck typing** | "If it walks like a duck and quacks like a duck, it's a duck." Python cares what an object **can do**, not what class it is. |
| **Interface** | The set of methods some code needs from an object. |
| **Protocol** | A written-down interface that mypy can check. No inheritance needed. |
| **ABC** | Abstract Base Class: a parent class that forces children to write certain methods. |
| **Dependency injection** | Giving an object the helpers it needs, instead of letting it create them itself. |

### Step 1: Python already works this way
```python
def shout_all(things):
    for thing in things:
        print(str(thing).upper())
```
`shout_all` works with a list, a tuple, a set, a generator, your `Playlist` from Day 19… anything iterable.
Nobody inherits from an "Iterable" class. They just have `__iter__`.

### Step 2: Your own duck
```python
class FileLog:
    def write(self, text):
        print(f"[file] {text}")

class MemoryLog:
    def __init__(self):
        self.lines = []
    def write(self, text):
        self.lines.append(text)

def process(order_id, log):
    log.write(f"processing {order_id}")
```
| Type this | You should see |
|---|---|
| `process(1, FileLog())` | `[file] processing 1` |
| `m = MemoryLog(); process(2, m); m.lines` | `['processing 2']` |

`process` doesn't care which class `log` is, only that it has `write`. The two classes share **no** parent.

### Step 3: The problem
What if someone passes an object **without** `write`? You find out only at runtime, with
`AttributeError`. And `log` has no type hint, so mypy can't help. Protocols fix exactly this.

---

## Level 2: Intermediate: `typing.Protocol`

### Step 1: Write the interface down
```python
from typing import Protocol

class Log(Protocol):
    def write(self, text: str) -> None: ...

def process(order_id: int, log: Log) -> None:
    log.write(f"processing {order_id}")
```
- `class Log(Protocol):` describes the shape: "has `write(text: str) -> None`".
- `...` (Ellipsis) is the body. A protocol only describes, it never does the work.
- `FileLog` and `MemoryLog` **don't change at all**. They don't inherit from `Log`.

### Step 2: mypy checks the shape
```python
class Broken:
    def save(self, text: str) -> None: ...

process(3, Broken())
```
✅ mypy says something like:
```
Argument 2 to "process" has incompatible type "Broken"; expected "Log"
note: "Broken" is missing following "Log" protocol member: write
```
This is called **structural typing**: types match by structure (their methods), not by name or family.

### Step 3: Dependency injection makes testing easy
```python
class OrderService:
    def __init__(self, log: Log) -> None:
        self.log = log            # given from outside, not created inside
    def place(self, order_id: int) -> None:
        self.log.write(f"placed {order_id}")
```
In the real program: `OrderService(FileLog())`. In a test: `OrderService(MemoryLog())`, then check `lines`.
No real files, no mocks needed (Day 25 builds on this).

> 🧠 **Depend on a Protocol, give the real object from outside.** This one habit makes code easy to test and change.

### Protocols with attributes and generics
```python
class Named(Protocol):
    name: str

class Store[T](Protocol):
    def get(self, key: str) -> T | None: ...
    def put(self, key: str, value: T) -> None: ...
```

---

## Level 3: Advanced: ABCs and runtime checks

### Abstract base classes
```python
from abc import ABC, abstractmethod

class Exporter(ABC):
    @abstractmethod
    def render(self, rows: list[dict[str, str]]) -> str: ...

    def export(self, rows: list[dict[str, str]]) -> str:      # shared, real code
        return self.render(rows) + "\n"

class CsvExporter(Exporter):
    def render(self, rows: list[dict[str, str]]) -> str:
        return "\n".join(",".join(row.values()) for row in rows)
```
| Type this | You should see |
|---|---|
| `Exporter()` | `TypeError: Can't instantiate abstract class Exporter without an implementation for abstract method 'render'` |
| `CsvExporter().export([{"a": "1"}])` | `'1\n'` |

An ABC:
- **forces** children to write the `@abstractmethod` methods. The error comes when you **create** an object.
- can **share real code** (`export` above). That's the main reason to choose an ABC.

### Protocol or ABC?
| | Protocol | ABC |
|---|---|---|
| Classes must inherit from it | No | Yes |
| Works with classes you don't own | Yes | No |
| Shares real code with children | No | Yes |
| Checked | by mypy, before running | at runtime, on object creation |
| Default choice for "needs these methods" | ✅ | |
| Default for "a family with shared logic" | | ✅ |

### Runtime checks with `@runtime_checkable`
```python
from typing import runtime_checkable

@runtime_checkable
class Closeable(Protocol):
    def close(self) -> None: ...
```
`isinstance(open("x.txt", "w"), Closeable)` → `True`. It only checks that the **method exists**, not its parameters
or return type. Use it sparingly.

### The template method pattern
`Exporter.export` above calls `self.render`, which the child writes. The parent defines the **steps**; children fill in
the details. Good with ABCs, and it's how many frameworks work.

---

## Level 4: Expert: professional notes
- **Standard protocols:** `collections.abc` holds ABCs for the built-in protocols (`Iterable`, `Sized`, `Mapping`…).
  `isinstance(x, Iterable)` works because they're designed for runtime checks.
- **Keep protocols small.** One to three methods. A function asks only for what it uses ("interface segregation").
  Small protocols are easier to fake in tests.
- **Define the protocol where it's used**, not where it's implemented. The service owns the `Log` protocol; the log classes
  don't need to know it exists.
- **Composition over inheritance:** wrap and delegate (Day 19) instead of building deep class trees. Inheritance couples
  child and parent tightly; every parent change can break children.
- **`abc.ABC` + `@property` + `@abstractmethod`** forces children to provide a property.
- **`__init_subclass__`** (Day 53) can register or check every subclass automatically, an alternative to ABCs for plugins.
- **Fakes beat mocks** for protocols: a 5-line in-memory class is clearer than configuring a `Mock` (Day 25).

---

## Pitfalls
- **Inheriting from a Protocol** by habit (`class FileLog(Log):`). It works, but it's unnecessary, and you lose the main benefit.
- **Forgetting `self`** in protocol methods: mypy will then say every class is incompatible.
- **Different parameter names:** mypy compares names too, because callers might use keywords. `write(self, msg)` doesn't match `write(self, text)`.
- **Expecting `isinstance` to work on a normal Protocol** → `TypeError` unless it's `@runtime_checkable`.
- **Using an ABC only to "declare" methods** with no shared code. A Protocol is lighter.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Protocol | `class Log(Protocol):` + `def write(self, text: str) -> None: ...` |
| Use it | `def process(log: Log) -> None:` · classes **don't** inherit it |
| Runtime check | `@runtime_checkable` → `isinstance(x, Proto)` (only checks names) |
| ABC | `class Base(ABC):` + `@abstractmethod` · can share real code |
| Can't create | `TypeError: Can't instantiate abstract class` |
| Injection | `Service(log=FileLog())` in real code, `Service(log=MemoryLog())` in tests |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. `from collections.abc import Iterable`. What does `isinstance("abc", Iterable)` give? And `isinstance(5, Iterable)`?
2. Without `@runtime_checkable`, what does `isinstance(FileLog(), Log)` raise?
3. What does `Exporter.__abstractmethods__` show?
4. Can a class inherit from both an ABC and use a Protocol for its own dependency?
5. What does `help(Protocol)` say about structural subtyping?

<details><summary>Answers</summary>

1. `True` and `False`.
2. `TypeError: Instance and class checks can only be used with @runtime_checkable protocols`.
3. `frozenset({'render'})`.
4. Yes. They solve different problems and mix freely.
5. It explains that classes are compatible if they have the protocol's members, without inheriting.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/day21/`. All the logic is yours.

### Drill 1: Beginner: `practice/day21/notifier.py`
**Goal:** send messages through any channel.

1. A `Notifier` protocol with `send(to: str, message: str) -> bool`.
2. Three classes **without** inheritance: `EmailNotifier`, `SmsNotifier` (fails, returns `False`, for numbers not starting with `+`)
   and `FakeNotifier` (records every call in a list).
3. `notify_all(notifier: Notifier, people: list[str], message: str) -> int` returns how many were sent.

Print exactly:
```
email to ada@example.com: Server is down
email to bob@example.com: Server is down
sent 2
sms to +4912345: Server is down
sent 1
fake recorded: [('x', 'test')]
```
The SMS run uses `["+4912345", "0170"]`. `mypy --strict` must pass.

<details><summary>Hint 1</summary>The protocol's method body is `...`.</details>
<details><summary>Hint 2</summary>`sum(1 for p in people if notifier.send(p, message))` counts successes (Day 06).</details>
<details><summary>Hint 3</summary>The fake stores tuples `(to, message)` in a list attribute created in `__init__`.</details>

### Drill 2: Intermediate: `practice/day21/storage.py`
**Goal:** one service, two interchangeable storage backends.

1. `StorageBackend` protocol: `load(key: str) -> str | None`, `save(key: str, value: str) -> None`, `keys() -> list[str]`.
2. `InMemoryStorage` (a dict) and `JsonFileStorage(path: Path)` (one JSON file holding a dict; creates it if missing).
3. `NoteService(storage)` with `add(title, text)`, `read(title)`, `titles()` (sorted).
   Adding a title that exists raises `ValueError`.
4. At the bottom, run the **same** function `demo(service)` once with each backend. The output must be identical.

<details><summary>Hint 1</summary>`JsonFileStorage` reads the whole file, changes the dict, writes it back (Day 09).</details>
<details><summary>Hint 2</summary>For the file version, use a temporary folder: `tempfile.TemporaryDirectory()`.</details>
<details><summary>Hint 3</summary>`NoteService` must never mention `InMemoryStorage` or `JsonFileStorage`. Only the protocol.</details>

### Drill 3: Advanced: `practice/day21/report_exporter.py`
**Goal:** an ABC with shared logic, plus a Protocol for its input.

1. `RowSource` protocol: `rows() -> Iterable[dict[str, str]]`.
2. `ReportExporter(ABC)` with a real method `export(source) -> str` that collects rows, sorts them by the `"name"` key,
   then calls three abstract methods: `header(columns)`, `line(row)`, `footer(count)`.
3. `CsvExporter`, `MarkdownExporter` (a table with `|`) and `TextExporter` (aligned columns).
4. Show that creating `ReportExporter()` directly fails, and print one report in all three formats.

<details><summary>Hint 1</summary>The columns come from the first row's keys. What if there are no rows?</details>
<details><summary>Hint 2</summary>`export` is the template method: it defines the order of the steps.</details>
<details><summary>Hint 3</summary>For `TextExporter`, compute each column's width with `max(len(...))` over the header and all rows.</details>

### Expert stretch goals (optional)
1. Make `StorageBackend` generic: `StorageBackend[T]`, with a `JsonFileStorage` that only accepts `str` and an in-memory one for any `T`.
2. Write a `LoggingStorage` that **wraps** any backend and logs every call (composition + delegation).
3. Use `@runtime_checkable` to accept either a `RowSource` or a plain list of dicts in `export`.

---

## Self-check (tick honestly before saying "done")
- [ ] I can explain duck typing in one sentence.
- [ ] I can write a Protocol and a function that uses it **without looking at this page**.
- [ ] I know why the implementing classes don't need to inherit from the Protocol.
- [ ] I can write an ABC and explain when to choose it over a Protocol.
- [ ] I can inject a fake object to test a service.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 22: Enums, Literals and pattern matching](day-22-enums-match.md)
