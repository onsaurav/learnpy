# Day 22: Enums, Literals & Structural Pattern Matching (`match` / `case`)

**Time:** 3 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up and Level 1 (enums) |
| 2 | Level 2 (`match` basics) and Drill 1 |
| 3 | Level 3 (dict and class patterns), then Drill 2 if time allows |

**Today you will:**
- Replace loose strings like `"paid"` with enums, so typos become errors.
- Use `Literal` to allow only a few exact values.
- Use `match` / `case` to take data apart and choose what to do, in one readable block.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–21, answer before opening)
1. What does a `Protocol` describe, and does a class have to inherit from it?
2. What does `TypedDict` give you over a plain dict?
3. What does `if user is not None:` do for mypy?
4. How do you unpack `"go north".split()` into two names?
5. What does `*rest` collect in `first, *rest = [1, 2, 3]`?

<details><summary>Answers</summary>

1. A set of methods (a shape). No, classes match by structure.
2. Checked keys and value types, before running.
3. Narrows the type, so inside the `if` the value isn't `None`.
4. `verb, direction = "go north".split()`
5. `[2, 3]`, the remaining items as a list.
</details>

---

## Level 1: Beginner: enums

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Enum** | A fixed set of named constants: `Status.PAID`, `Status.SHIPPED`. |
| **Member** | One value of an enum: `Status.PAID`. |
| **`Literal`** | A type hint allowing only exact values: `Literal["r", "w"]`. |
| **Pattern** | A shape that `match` compares data against, and takes apart. |
| **Guard** | An extra `if` condition on a `case`. |

### Step 1: The problem with strings
```python
def ship(status):
    if status == "payed":      # typo! this is never true, and nothing warns you
        ...
```

### Step 2: An enum
```python
from enum import Enum

class Status(Enum):
    NEW = 1
    PAID = 2
    SHIPPED = 3
```
| Type this | You should see |
|---|---|
| `Status.PAID` | `<Status.PAID: 2>` |
| `Status.PAID.name` / `.value` | `'PAID'` / `2` |
| `Status(2)` | `<Status.PAID: 2>` (look up by value) |
| `Status["PAID"]` | `<Status.PAID: 2>` (look up by name) |
| `list(Status)` | all three members, in order |
| `Status.PAYED` | `AttributeError` — the typo is caught! |
| `Status(9)` | `ValueError: 9 is not a valid Status` |
| `Status.PAID is Status(2)` | `True`: each member exists only once |

Compare members with `is` or `==`. Both work, because there's only one of each.

### Step 3: `StrEnum` for text values
```python
from enum import StrEnum, auto

class Color(StrEnum):
    RED = auto()
    GREEN = auto()
```
| Type this | You should see |
|---|---|
| `Color.RED` | `<Color.RED: 'red'>` |
| `Color.RED == "red"` | `True`: a `StrEnum` member **is** a string |
| `Color("green")` | `<Color.GREEN: 'green'>` |
| `f"{Color.RED}"` | `'red'` |

`auto()` with `StrEnum` uses the lower-case name as the value. `StrEnum` is the best choice when values go into JSON,
databases or URLs, because they're already strings.

| Enum type | Members behave like |
|---|---|
| `Enum` | only themselves |
| `StrEnum` | `str` |
| `IntEnum` | `int` |
| `Flag` | combinable bits: `Perm.READ \| Perm.WRITE` |

---

## Level 2: Intermediate: `match` / `case` basics

### Step 1: Match exact values
```python
def describe(status: Status) -> str:
    match status:
        case Status.NEW:
            return "waiting for payment"
        case Status.PAID | Status.SHIPPED:
            return "in progress"
```
- `match` takes a value. Each `case` is tried **from top to bottom**. The first that fits runs. No fall-through.
- `|` means "or" inside a pattern.
- Enum members use the dotted name `Status.NEW`. A bare name would mean something else (see Step 3).

### Step 2: The catch-all `_`
```python
match code:
    case 200:
        print("ok")
    case 404:
        print("not found")
    case _:
        print("something else")
```
`_` matches anything. Put it **last**.

### Step 3: Sequence patterns: take lists apart
```python
def command(line: str) -> str:
    match line.split():
        case ["quit"]:
            return "bye"
        case ["go", direction]:
            return f"walking {direction}"
        case ["take", *items]:
            return f"taking {', '.join(items)}"
        case []:
            return "say something"
        case _:
            return "unknown"
```
| Type this | You should see |
|---|---|
| `command("go north")` | `'walking north'` |
| `command("take key lamp")` | `'taking key, lamp'` |
| `command("go")` | `'unknown'` (needs exactly 2 words) |
| `command("")` | `'say something'` |

> 🧠 A **bare name** like `direction` in a pattern is a **capture**: it matches anything and stores it.
> A **dotted name** like `Status.NEW`, or a literal like `"go"`, is **compared**.

### Step 4: Guards
```python
match line.split():
    case ["withdraw", amount] if amount.isdecimal() and int(amount) > 1000:
        return "needs approval"
    case ["withdraw", amount]:
        return f"withdrawing {amount}"
```
The `if` after the pattern is a guard. If it's false, Python moves on to the next case.

---

## Level 3: Advanced: dict, class and nested patterns

### Mapping patterns: JSON events
```python
def handle(event: dict[str, object]) -> str:
    match event:
        case {"type": "payment", "amount": float() | int() as amount} if amount > 1000:
            return f"big payment {amount}"
        case {"type": "payment", "amount": float() | int() as amount}:
            return f"payment {amount}"
        case {"type": "signup", "user": {"email": str(email)}}:
            return f"welcome {email}"
        case {"type": str(kind)}:
            return f"ignored {kind}"
        case _:
            return "invalid event"
```
- A mapping pattern checks that the keys **exist** with matching values. Extra keys are allowed.
- `float()` / `int()` / `str()` check the **type**. `str(email)` checks it's a str **and** captures it.
- `as amount` captures whatever matched the part before it.
- Patterns nest: `{"user": {"email": ...}}` digs into a dict inside a dict.

### Class patterns: dataclasses
```python
from dataclasses import dataclass

@dataclass
class Point:
    x: int
    y: int

def where(p: Point) -> str:
    match p:
        case Point(x=0, y=0):
            return "origin"
        case Point(x=0):
            return "on the y axis"
        case Point(x=x, y=y) if x == y:
            return "on the diagonal"
        case Point():
            return "somewhere"
```
Dataclasses also allow positional patterns, `case Point(0, 0):`, because they define `__match_args__`.

### `Literal` for exact values
```python
from typing import Literal

type Mode = Literal["read", "write"]

def open_file(path: str, mode: Mode) -> None: ...
open_file("a.txt", "raed")     # mypy error: not a valid Mode
```
Lighter than an enum. Good for parameters with 2–4 fixed options.

### Exhaustiveness: let mypy check you handled every case
```python
from typing import assert_never

def label(status: Status) -> str:
    match status:
        case Status.NEW:
            return "new"
        case Status.PAID:
            return "paid"
        case _:
            assert_never(status)   # mypy error: Status.SHIPPED is not handled
```
When you add a member to `Status` later, mypy points to every `match` you forgot to update.

---

## Level 4: Expert: professional notes
- **`match` is not a `switch`**: its power is **destructuring** (taking data apart). For simple value lookups, a dict
  of functions (Day 14) is often shorter.
- **Order matters**: put specific patterns before general ones. A `case {"type": str(kind)}` placed first would swallow everything.
- **Mapping patterns ignore extra keys**. Add `**rest` to capture them, or check `case {"type": "x", **rest} if not rest:` to forbid them.
- **Sequence patterns don't match strings**: `case [a, b]:` doesn't match `"ab"`. A deliberate choice to avoid surprises.
- **Enums in databases/JSON:** store `.value`, never the member name, so renaming in code doesn't corrupt data.
- **`@enum.unique`** forbids two members with the same value. **`enum.member`/`nonmember`** control what becomes a member.
- **Enums can have methods and properties**, e.g. `Status.PAID.can_ship()`. Keep state-machine rules close to the states.
- Validation of untrusted JSON is still Pydantic's job (Day 23). `match` is for routing data that's already shaped.

---

## Pitfalls
- **`case NEW:`** (bare name) captures **anything** and binds it to `NEW`. Always write `Status.NEW`.
- **Putting `case _:` first** makes every later case unreachable. Python raises `SyntaxError: wildcard makes remaining patterns unreachable`.
- **Comparing an enum to its value with `Enum`** (not `StrEnum`): `Status.PAID == 2` is `False`. Use `Status(2)` or `.value`.
- **Forgetting `()` in type patterns**: `case str:` captures; `case str():` checks the type.
- **Expecting `match` to raise when nothing matches.** It doesn't. It just does nothing. Add `case _:`.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Enum | `class S(Enum): A = 1` · `S.A.name` `S.A.value` `S(1)` `S["A"]` `list(S)` |
| Text enum | `class C(StrEnum): RED = auto()` → `'red'`, equal to the string |
| Literal | `Literal["read", "write"]` |
| match | `match x:` · `case 200:` · `case A \| B:` · `case _:` (last) |
| Sequence | `case ["go", direction]:` · `case ["take", *items]:` · `case []:` |
| Mapping | `case {"type": "pay", "amount": int() as amt}:` |
| Class | `case Point(x=0, y=y):` |
| Guard | `case [...] if condition:` |
| Exhaustive | `case _: assert_never(x)` |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. What does `Status.__members__` show?
2. What does `len(Status)` give? Can you loop over `Color`?
3. Does `case ["go", d]:` match the tuple `("go", "west")`?
4. What happens with `match "ab": case [a, b]: print(a)`?
5. What is `Point.__match_args__`?

<details><summary>Answers</summary>

1. A read-only mapping from names to members.
2. `3`. Yes, in definition order.
3. Yes: sequence patterns match lists and tuples.
4. Nothing: strings don't match sequence patterns.
5. `('x', 'y')`.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/day22/`. All the logic is yours.

### Drill 1: Beginner: `practice/day22/order_status.py`
**Goal:** an order state machine with an enum.

1. `OrderStatus(StrEnum)`: `NEW`, `PAID`, `SHIPPED`, `DELIVERED`, `CANCELLED`.
2. `next_statuses(status) -> set[OrderStatus]` with a `match`: NEW → PAID or CANCELLED; PAID → SHIPPED or CANCELLED;
   SHIPPED → DELIVERED; DELIVERED and CANCELLED → nothing.
3. `move(current, target_text)` converts the text to an enum (a bad text gives a clear error) and checks the move is allowed.

Print exactly:
```
new -> paid: ok
paid -> delivered: not allowed
shipped -> lost: unknown status 'lost'
delivered: final
```

<details><summary>Hint 1</summary>`OrderStatus("paid")` converts text. It raises `ValueError` for unknown text.</details>
<details><summary>Hint 2</summary>`case OrderStatus.DELIVERED | OrderStatus.CANCELLED:` handles both final states.</details>
<details><summary>Hint 3</summary>A status is final when `next_statuses` returns an empty set (falsy, Day 05).</details>

### Drill 2: Intermediate: `practice/day22/text_adventure.py`
**Goal:** a command parser with sequence patterns.

Handle these commands from a list of input lines (no `input()` needed):
`look`, `go <north|south|east|west>`, `take <item> [<item> ...]`, `drop <item>`, `inventory`, `quit`.
Anything else → `I don't understand '<line>'`. `go up` → `You can't go up`.
Keep an inventory (a list). `drop` of an item you don't have → `You don't have <item>`.

Run it on 8 lines of your choice, including at least two invalid ones, and print one response per line.

<details><summary>Hint 1</summary>`match line.lower().split():`</details>
<details><summary>Hint 2</summary>`case ["go", ("north" | "south" | "east" | "west") as direction]:` checks the allowed values.</details>
<details><summary>Hint 3</summary>`case ["go", other]:` placed **after** it catches bad directions.</details>

### Drill 3: Advanced: `practice/day22/dispatcher.py`
**Goal:** route and validate 5 JSON event shapes.

Read these lines (type them as data) and handle each with one `match`:
```
{"type": "signup", "user": {"email": "ada@example.com", "plan": "pro"}}
{"type": "payment", "amount": 25.5, "currency": "EUR"}
{"type": "payment", "amount": 5000, "currency": "EUR"}
{"type": "refund", "payment_id": 17, "reason": "damaged"}
{"type": "batch", "events": [{"type": "signup", "user": {"email": "bob@example.com", "plan": "basic"}}]}
{"type": "payment", "amount": "lots"}
not json at all
```
1. An `EventType(StrEnum)` for the known types. `plan` must be a `Literal["basic", "pro"]` value.
2. Payments over 1000 → `REVIEW`. `batch` handles its inner events **recursively**.
3. Bad JSON and bad shapes are reported, never crash.

Print one line per event (indent batch children by 2 spaces).

<details><summary>Hint 1</summary>`json.loads` inside `try` / `except json.JSONDecodeError` (Day 08, Day 09).</details>
<details><summary>Hint 2</summary>`case {"type": "batch", "events": list(events)}:` then call the same function for each child with a deeper indent.</details>
<details><summary>Hint 3</summary>`"plan": "basic" | "pro" as plan` restricts and captures in one pattern.</details>

### Expert stretch goals (optional)
1. Add `assert_never` to Drill 1 and add a new status `RETURNED`. Watch mypy point to the `match`.
2. Give `OrderStatus` a method `can_move_to(other)` so the rules live inside the enum.
3. Use a `Flag` enum for permissions (`READ | WRITE | DELETE`) and check combinations with `in`.

---

## Self-check (tick honestly before saying "done")
- [ ] I can create an `Enum` and a `StrEnum` and look members up by name and value **without looking at this page**.
- [ ] I know the difference between a capture (`case x:`) and a value pattern (`case Status.X:`).
- [ ] I can write sequence, mapping and class patterns, with a guard.
- [ ] I know why `case _:` must be last.
- [ ] I know when `Literal` is enough and when to use an enum.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 23: Runtime validation with Pydantic v2](day-23-pydantic.md)
