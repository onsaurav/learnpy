# Day 18: Dataclasses for Clean Data Models

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2 |
| 2 | Level 3, Drill 1, then Drill 2 if time allows |

**Today you will:**
- Write data classes in 3 lines instead of 20.
- Make objects that can't be changed by accident (frozen).
- Check your data the moment an object is created (`__post_init__`).

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–17, answer before opening)
1. What is `self`, and who passes it in?
2. Where does a `@property` setter store the real value, and why not under the same name?
3. What does `@classmethod` receive as its first argument?
4. What does `super().__init__(...)` do?
5. Why is `items = []` at class level dangerous?

<details><summary>Answers</summary>

1. The object the method works on. Python passes it in: `a.m()` is `Cls.m(a)`.
2. In `self._name`. Assigning to the same name would call the setter again, forever.
3. The class (`cls`).
4. Runs the parent's `__init__`, so the parent sets up its part.
5. One list is shared by every object.
</details>

---

## Level 1: Beginner: less typing, same class

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Dataclass** | A class mainly for holding data. Python writes the boring methods for you. |
| **Field** | One piece of data in a dataclass, written as `name: type`. |
| **Frozen** | Can't be changed after creation. |
| **Value object** | An object defined only by its values: two with the same values are equal. |

### Step 1: The long way (what you wrote on Day 17)
```python
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y
    def __repr__(self):
        return f"Point(x={self.x!r}, y={self.y!r})"
    def __eq__(self, other):
        return (self.x, self.y) == (other.x, other.y)
```

### Step 2: The dataclass way
```python
from dataclasses import dataclass

@dataclass
class Point:
    x: float
    y: float
```
| Type this | You should see |
|---|---|
| `p = Point(1, 2)` | nothing |
| `p` | `Point(x=1, y=2)` |
| `p == Point(1, 2)` | `True` |
| `p.x = 10; p` | `Point(x=10, y=2)` |

`@dataclass` reads the `name: type` lines and **generates** `__init__`, `__repr__` and `__eq__`.

> 🧠 The type hints are **required** in a dataclass: a line without `: type` is not a field.
> But Python doesn't check the types at runtime. `Point("a", "b")` works. mypy and Pylance catch it.

### Step 3: Default values
```python
@dataclass
class Task:
    title: str
    done: bool = False
    priority: int = 3
```
| Type this | You should see |
|---|---|
| `Task("Write")` | `Task(title='Write', done=False, priority=3)` |
| `Task("Ship", priority=1)` | `Task(title='Ship', done=False, priority=1)` |

Fields **without** a default must come before fields **with** one, like function parameters (Day 07).

### Step 4: Lists need `field(default_factory=...)`
```python
from dataclasses import dataclass, field

@dataclass
class Order:
    customer: str
    items: list[str] = field(default_factory=list)
```
| Type this | You should see |
|---|---|
| `a = Order("Ada"); b = Order("Bob")` | nothing |
| `a.items.append("pen"); b.items` | `[]` |

`default_factory=list` calls `list()` for **every new object**, so each gets its own list.
Writing `items: list[str] = []` raises `ValueError: mutable default ... is not allowed`.
Python stops you from making the mutable default trap of Day 07.

---

## Level 2: Intermediate: frozen, slots, order

### Frozen: values that can't change
```python
@dataclass(frozen=True)
class Money:
    amount: int        # in cents
    currency: str
```
| Type this | You should see |
|---|---|
| `m = Money(500, "EUR")` | nothing |
| `m.amount = 1` | `FrozenInstanceError: cannot assign to field 'amount'` |
| `{m: "price"}` | works: frozen dataclasses are hashable (Day 04) |

To "change" a frozen object, make a new one with `replace`:
```python
from dataclasses import replace
cheaper = replace(m, amount=400)
```
`m` is unchanged. `cheaper` is a new `Money(amount=400, currency='EUR')`.

### Slots: less memory, no typos
```python
@dataclass(slots=True)
class Pixel:
    x: int
    y: int
```
| Type this | You should see |
|---|---|
| `p = Pixel(1, 2); p.z = 3` | `AttributeError: 'Pixel' object has no attribute 'z'` |

With `slots=True`, an object can only have the declared fields. A typo like `p.colour = ...` fails
instead of silently creating a new attribute. It also uses less memory (Day 55).

> 🧠 A good default for data models: `@dataclass(frozen=True, slots=True)`.

### Order: compare with `<`
```python
@dataclass(order=True)
class Version:
    major: int
    minor: int
```
`Version(1, 2) < Version(1, 10)` → `True`. It compares the fields **in order**, like tuples (Day 03).
`sorted(versions)` now works.

### Turning objects into dicts
```python
from dataclasses import asdict, astuple
asdict(Task("Write"))   # {'title': 'Write', 'done': False, 'priority': 3}
```
`asdict` goes deep: nested dataclasses and lists become dicts and lists too. Handy before `json.dumps` (Day 09).

### Keyword-only fields
`@dataclass(kw_only=True)` forces `Task(title="Write")`. Good when there are many fields of the same type.

---

## Level 3: Advanced: checking data with `__post_init__`

### Step 1: Validation after the generated `__init__`
```python
@dataclass(frozen=True)
class Discount:
    percent: int

    def __post_init__(self):
        if not 0 < self.percent <= 100:
            raise ValueError(f"percent must be 1-100, got {self.percent}")
```
| Type this | You should see |
|---|---|
| `Discount(10)` | `Discount(percent=10)` |
| `Discount(150)` | `ValueError: percent must be 1-100, got 150` |

The generated `__init__` sets the fields, then calls `__post_init__` if you wrote one.

### Step 2: Computed fields
```python
@dataclass
class Line:
    price: float
    quantity: int
    total: float = field(init=False)

    def __post_init__(self):
        self.total = self.price * self.quantity
```
`init=False` means "not a parameter of `__init__`". You fill it in `__post_init__`.
For a **frozen** class, `self.total = ...` is blocked. Use a `@property` instead (Day 17), which is usually cleaner anyway.

### Step 3: Controlling which fields matter
| Option | Effect |
|---|---|
| `field(repr=False)` | Hide it from the repr (e.g. a password) |
| `field(compare=False)` | Ignore it in `==` and `<` (e.g. a timestamp) |
| `field(default=0)` | Same as `= 0`, but lets you add the options above |

### Step 4: Inspect a dataclass
```python
from dataclasses import fields
[f.name for f in fields(Task)]    # ['title', 'done', 'priority']
```

---

## Level 4: Expert: professional notes
- **Dataclass vs class vs Pydantic:** a dataclass for **your own** data inside the program (trusted).
  Pydantic (Day 23) for data from **outside** (JSON, users, APIs) that must be checked and converted.
  A normal class when behaviour matters more than data.
- **Frozen + `__post_init__` normalising:** to fix a value in a frozen class, use
  `object.__setattr__(self, "name", value)`. It works, but it's a sign to consider a property or a classmethod.
- **`eq=True` + mutable = unhashable.** A normal `@dataclass` sets `__hash__ = None`, because a changing object
  in a set breaks the set. Frozen makes it hashable again.
- **Inheritance with defaults** is awkward: a child can't add a field without a default after a parent's field with one.
  `kw_only=True` solves it.
- **`typing.NamedTuple`** is the immutable, tuple-based alternative: unpackable and lightweight.
  Use it when tuple behaviour (unpacking, indexing) is part of the design.
- **`dataclasses.KW_ONLY`** as a pseudo-field makes all fields after it keyword-only.
- Generated methods are real code, so dataclasses are as fast as hand-written classes.

---

## Pitfalls
- **`items: list = []`** fails. Use `field(default_factory=list)`.
- **Forgetting the type hint:** `count = 0` without `: int` is a class attribute, not a field. It's not in `__init__`.
- **Expecting type checking at runtime:** `Point("a", "b")` works. Only mypy/Pylance notice.
- **`frozen=True` is shallow:** a frozen object holding a list can still have that list changed. Use a `tuple`.
- **A field without a default after one with a default:** `TypeError: non-default argument follows default argument`.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Basic | `@dataclass` + `name: type` lines → `__init__`, `__repr__`, `__eq__` |
| Options | `frozen=True` `slots=True` `order=True` `kw_only=True` |
| Defaults | `x: int = 0` · `tags: list[str] = field(default_factory=list)` |
| Field options | `field(init=False)` `field(repr=False)` `field(compare=False)` |
| Validate | `def __post_init__(self): ... raise ValueError(...)` |
| Change frozen | `new = replace(old, amount=5)` |
| Convert | `asdict(obj)` `astuple(obj)` `fields(Cls)` |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. Is a normal `@dataclass` object hashable? Try `{Task("a")}`.
2. What does `help(Point)` show for `__init__`?
3. Does `Version(1, 2) == (1, 2)` give `True`?
4. What does `asdict` do with a list of dataclasses inside a dataclass?
5. With `slots=True`, what does `vars(p)` give?

<details><summary>Answers</summary>

1. No: `TypeError: unhashable type: 'Task'`. `eq=True` without `frozen=True` removes the hash.
2. `__init__(self, x: float, y: float) -> None`, the generated signature.
3. `False`. Dataclasses only compare with the same class.
4. It converts each item into a dict as well.
5. `TypeError`: slotted objects have no `__dict__`.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/day18/`. All the logic is yours.

### Drill 1: Beginner: `practice/day18/contacts.py`
**Goal:** a contact book with dataclasses.

1. `Contact` with `name`, `email`, `tags` (a list, default empty) and `favorite` (default `False`).
2. Create three contacts. Add a tag to one of them and show that the others' tags are still empty.
3. Print the contacts sorted by name, then the names of the favorites.

Print exactly (your data may differ, the shape must match):
```
Contact(name='Ada', email='ada@example.com', tags=['math'], favorite=True)
Contact(name='Bob', email='bob@example.com', tags=[], favorite=False)
Contact(name='Zoe', email='zoe@example.com', tags=[], favorite=True)
favorites: Ada, Zoe
```

<details><summary>Hint 1</summary>`field(default_factory=list)` for the tags.</details>
<details><summary>Hint 2</summary>`sorted(contacts, key=lambda c: c.name)`.</details>
<details><summary>Hint 3</summary>A comprehension with `if c.favorite` inside `", ".join(...)`.</details>

### Drill 2: Intermediate: `practice/day18/cart.py`
**Goal:** a shopping cart domain model that protects itself.

1. `CartItem(sku, price_cents, quantity)`: frozen, slots. `quantity` must be 1–99 and `price_cents` > 0 (`__post_init__`).
   A property `total_cents`.
2. `Discount(code, percent)`: frozen. `percent` 1–100.
3. `Cart`: holds a list of items and an optional discount (`Discount | None = None`).
   Methods `add(item)` (adding the same sku again adds up the quantity, by **replacing** the frozen item),
   `subtotal_cents()`, `total_cents()` (after discount, rounded down to whole cents).

Print exactly, for 2× pen at 150, 1× book at 1299, then 1× pen again, with discount `SAVE10` (10%):
```
pen x3 = 4.50
book x1 = 12.99
subtotal: 17.49
total: 15.74
```

<details><summary>Hint 1</summary>Money in whole cents (`int`) avoids float rounding problems. Format with `cents / 100:.2f`.</details>
<details><summary>Hint 2</summary>To "change" a frozen item: `replace(old, quantity=old.quantity + new.quantity)`, then put it back in the list at the same index.</details>
<details><summary>Hint 3</summary>Rounding down: `subtotal * (100 - percent) // 100`.</details>

### Drill 3: Advanced: `practice/day18/inventory.py`
**Goal:** sortable, comparable value objects.

1. `Product(category, name, price_cents, updated_at)`: frozen, `order=True`. Products sort by category, then name.
   `updated_at` must **not** affect `==` or sorting, and must not show in the repr.
2. Build a list of 6 products with two duplicates that differ only in `updated_at`. Use a `set` to remove the duplicates.
3. Save the unique products to `practice/day18/inventory.json` with `asdict`, and load them back into `Product` objects.
   Check that the loaded list equals the original.

<details><summary>Hint 1</summary>`field(compare=False, repr=False)`.</details>
<details><summary>Hint 2</summary>A `datetime` can't go straight into JSON. Convert it to text with `.isoformat()` before saving and back with `fromisoformat` after loading.</details>
<details><summary>Hint 3</summary>`Product(**row)` builds an object from a dict whose keys match the field names (Day 07).</details>

### Expert stretch goals (optional)
1. Compare memory: create 100 000 `Pixel` objects with and without `slots=True`, and measure with `tracemalloc` (Day 55 preview).
2. Write `Money` with a `__add__` that refuses to add different currencies (Day 19 preview).
3. Rewrite `Product` as a `typing.NamedTuple` and list what you gain and lose.

---

## Self-check (tick honestly before saying "done")
- [ ] I can write a dataclass with defaults and a list field **without looking at this page**.
- [ ] I know what `frozen`, `slots` and `order` each do.
- [ ] I can validate fields in `__post_init__`.
- [ ] I can "change" a frozen object with `replace`.
- [ ] I know when to use a dataclass and when Pydantic (Day 23).
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 19: The data model (dunder methods)](day-19-dunder-methods.md)
