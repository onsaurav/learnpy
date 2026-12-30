# Day 53: Internals: Descriptors and `__init_subclass__`

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2, Drill 1 |
| 2 | Level 3 and 4, Drill 2, then Drill 3 if time allows |

**Today you will:**
- Understand what really happens when you write `obj.attr`.
- Write descriptors: reusable attribute logic (the engine behind `property`, methods, and ORM columns).
- Hook into subclass creation with `__init_subclass__`, to build plugin registries.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–52, answer before opening)
1. What does `@property` give you over a plain attribute (Day 17)?
2. What's in `obj.__dict__`, and what's in `type(obj).__dict__`?
3. What does `vars(obj)` return?
4. What does `getattr(obj, "name", default)` do?
5. In SQLAlchemy, `Task.title` (on the class) and `task.title` (on an instance) give very different things. What do they give?

<details><summary>Answers</summary>

1. Code runs on get/set (validation, computed values) while the caller still writes `obj.x`.
2. The instance's own attributes / the class's attributes and methods.
3. `obj.__dict__`.
4. Reads the attribute by name, returning `default` instead of raising `AttributeError`.
5. On the class: a column expression for queries (`Task.title == "x"`). On an instance: the actual value (a `str`). That's a descriptor at work.
</details>

---

## Level 1: Beginner: what a descriptor is

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Descriptor** | An object, stored on a **class**, that controls what happens when an attribute with its name is read, set or deleted on instances. |
| **`__get__`** | Called on read: `obj.attr`. |
| **`__set__`** | Called on write: `obj.attr = value`. |
| **`__set_name__`** | Called once, when the class is created, telling the descriptor its attribute name. |
| **Data descriptor** | Has `__set__` (or `__delete__`). Wins over the instance's `__dict__`. |
| **Non-data descriptor** | Only `__get__`. The instance's `__dict__` wins over it. |

### Why it exists
You have 6 fields that must all be non-negative numbers. Six `@property` pairs are 36 lines of copy-paste.
One descriptor class, used 6 times, is one rule in one place.

### Step 1: The smallest descriptor (try it in the REPL)
```python
class Loud:
    def __get__(self, obj, objtype=None):
        return "you read me!"

class Thing:
    x = Loud()          # on the CLASS
```
```python
>>> Thing().x
'you read me!'
```
✅ Reading `x` called `Loud.__get__`. `obj` is the instance; `objtype` is the class.

### Step 2: A validating descriptor
```python
class NonNegative:
    def __set_name__(self, owner, name):
        self.private = "_" + name
    def __get__(self, obj, objtype=None):
        if obj is None:
            return self                     # accessed on the class itself
        return getattr(obj, self.private)
    def __set__(self, obj, value):
        if value < 0:
            raise ValueError(f"{self.private[1:]} must be >= 0, got {value}")
        setattr(obj, self.private, value)
```
```python
>>> class Product:
...     price = NonNegative()
...     def __init__(self, price): self.price = price      # goes through __set__!
>>> p = Product(3); p.price, vars(p)
(3, {'_price': 3})
>>> Product(-1)
ValueError: price must be >= 0, got -1
```
✅ The value lives in the instance (`_price`), the rule lives in the descriptor, used by any number of classes and fields.

> 🧠 Store per-instance data **on the instance**, never on the descriptor (`self.value = ...`): the descriptor is shared by all instances.

---

## Level 2: Intermediate: the lookup rules

### What `obj.attr` does, in order
1. Look for `attr` on the **class** (and its parents). If it's a **data descriptor** → call its `__get__`. Done.
2. Else, look in `obj.__dict__`. If found → return it. Done.
3. Else, if the class attribute is a **non-data descriptor** → call its `__get__`. Done.
4. Else, if it's a plain class attribute → return it.
5. Else → `__getattr__` if defined, otherwise `AttributeError`.

### You've used descriptors all along
| Thing | Descriptor kind | What `__get__` does |
|---|---|---|
| a function in a class (a method) | non-data | binds `self`: `obj.method` becomes a **bound method** |
| `property` | data (`__get__` + `__set__`) | calls your getter |
| `classmethod` / `staticmethod` | non-data | binds the class / binds nothing |
| `functools.cached_property` | non-data | computes once, stores in `obj.__dict__`; next reads find it there (rule 2) |
| SQLAlchemy `Mapped` columns | data | class → expression, instance → value |

Try it:
```python
>>> class A:
...     def f(self): ...
>>> A.__dict__["f"]                 # the plain function
>>> A.__dict__["f"].__get__(A(), A) # what A().f really does: a bound method
```

---

## Level 3: Advanced: `__init_subclass__`

### The problem
You want every subclass of `Exporter` to register itself by name, so `get_exporter("csv")` finds `CsvExporter`, without a manual list to maintain.

### The hook
```python
class Exporter:
    registry: dict[str, type["Exporter"]] = {}

    def __init_subclass__(cls, /, key: str | None = None, **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        Exporter.registry[key or cls.__name__.lower()] = cls

class CsvExporter(Exporter, key="csv"): ...
class Json(Exporter): ...
```
```python
>>> Exporter.registry
{'csv': <class 'CsvExporter'>, 'json': <class 'Json'>}
```
`__init_subclass__` runs on the **parent**, once per subclass, at class-creation time. Extra keywords in the class line (`key="csv"`) arrive as arguments.
It's an implicit classmethod: `cls` is the new subclass.

### Also useful for checks
Raise `TypeError` in `__init_subclass__` if a subclass forgets a required class attribute (e.g. `file_extension`). The error happens at import time, not deep in a run.

### `__set_name__` + `__init_subclass__` together
A model base class can collect all its descriptor fields in `__init_subclass__` (look through `cls.__dict__` for your descriptor type), giving you a list of fields, like dataclasses and ORMs do.

---

## Level 4: Expert: notes
- **When to write a descriptor:** the same attribute logic on many fields or many classes. For one field, `property` is clearer.
- **When to use `__init_subclass__`:** registries, validation of subclasses, simple configuration. It replaces most uses of **metaclasses**, which are harder to read and combine.
- **Typing descriptors:** use `typing.overload` on `__get__` (`obj: None → Self`, `obj: T → int`) or make the descriptor `Generic[T]`. Pylance and mypy then know `p.price` is an `int`.
- **`__slots__` and descriptors:** slots are implemented **as descriptors** on the class (`Product.__dict__["x"]` is a `member_descriptor`).
- **Performance:** each descriptor access is a Python function call; for hot loops, plain attributes are faster.
- **Libraries:** Pydantic, SQLAlchemy, Django models and `attrs` all use these mechanisms. Reading their source is now within your reach.

---

## Pitfalls
- **Storing the value on the descriptor** (`self.value = value`) → all instances share one value.
- **Forgetting `if obj is None: return self`** → class access (`Product.price`) crashes, and so do tools like `help()`.
- **Using the same name for storage** (`setattr(obj, "price", ...)` inside `__set__` of `price`) → infinite recursion.
- **Non-data descriptor shadowed** by an instance attribute of the same name → your `__get__` is never called (that's how `cached_property` works, on purpose).
- **Forgetting `super().__init_subclass__(**kwargs)`** → breaks cooperative inheritance with other base classes.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Protocol | `__get__(self, obj, objtype=None)` · `__set__(self, obj, value)` · `__set_name__(self, owner, name)` |
| Class access | `if obj is None: return self` |
| Storage | on the instance, under a private name (`"_" + name`) |
| Priority | data descriptor > instance `__dict__` > non-data descriptor > class attribute |
| Built-ins | methods, `property`, `classmethod`, `staticmethod`, `cached_property`, slots |
| Subclass hook | `def __init_subclass__(cls, /, key=None, **kw): super().__init_subclass__(**kw); ...` |

---

## REPL explorations (use `dir()`, `type()`, `hasattr`)
1. `hasattr(property, "__set__")` and `hasattr(functools.cached_property, "__set__")`?
2. `type(A.__dict__["f"])` vs `type(A().f)` for a method `f`?
3. With `class S: __slots__ = ("x",)`, what is `type(S.__dict__["x"])`?
4. Put `q.__dict__["x"] = "inst"` on an instance whose class has a non-data descriptor `x`. What does `q.x` give?
5. What does `help(object.__init_subclass__)` say?

<details><summary>Answers</summary>

1. `True` (data descriptor), `False` (non-data: that's why the cached value in `__dict__` wins).
2. `function` vs `method` (a bound method).
3. `member_descriptor`.
4. `'inst'`: the instance dict beats a non-data descriptor.
5. It's called when the class is subclassed; the default does nothing; it may be overridden.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/day53/`. All the logic is yours.

### Drill 1: Beginner: `validated_range.py`
**Goal:** one validating descriptor, many fields.

**Requirements:**
- `Range(min_value, max_value)` descriptor with `__set_name__`, `__get__`, `__set__`. Error message: `temperature must be between -50 and 60, got 99`.
- A `WeatherReading` class with `temperature = Range(-50, 60)`, `humidity = Range(0, 100)`, `wind = Range(0, 400)`.
- Class access returns the descriptor itself. Two instances don't share values.
- Tests (pytest, in `test_validated_range.py`) for valid, invalid, boundaries and independence.

<details><summary>Hint 1</summary>Store min/max on the descriptor (shared config is fine). Store the **value** on the instance.</details>
<details><summary>Hint 2</summary>The public name for messages comes from `__set_name__`.</details>
<details><summary>Hint 3</summary>`min_value <= value <= max_value` is one chained comparison.</details>

### Drill 2: Intermediate: `typed_field.py`
**Goal:** a small "model" system.

**Requirements:**
- `Field(type_, *, default=MISSING)` descriptor that checks `isinstance` on set, with a clear error.
- A `Model` base class whose `__init_subclass__` collects all `Field`s into `cls._fields` (in definition order),
  and an `__init__(self, **kwargs)` that sets them, using defaults, and raises on missing or unknown names.
- `__repr__` like `User(name='Ann', age=3)`. Typed with overloads on `__get__` so Pylance knows the type.

<details><summary>Hint 1</summary>`cls.__dict__` keeps definition order. Filter with `isinstance(value, Field)`.</details>
<details><summary>Hint 2</summary>A sentinel: `MISSING = object()`, compared with `is`.</details>
<details><summary>Hint 3</summary>Make `Field` `Generic[T]`, with `@overload def __get__(self, obj: None, objtype: type) -> Self` and `@overload def __get__(self, obj: object, objtype: type) -> T`.</details>

### Drill 3: Advanced: `registry.py`
**Goal:** a plugin registry with checks.

**Requirements:**
- `Exporter` base with `__init_subclass__(cls, /, key: str, **kw)`: registers subclasses, raises `TypeError` for a duplicate key or a missing `file_extension` class attribute.
- 3 exporters (csv, json, markdown table) with `export(rows: list[dict[str, object]]) -> str`.
- `get_exporter(key) -> Exporter` and a small Typer command: `export data.json --format md`.
- Tests: registration, duplicate key error, missing attribute error, each format's output.

<details><summary>Hint 1</summary>Abstract intermediate classes may want to opt out of registration: a `key=None` meaning "don't register".</details>
<details><summary>Hint 2</summary>Duplicate check: `if key in cls.registry: raise TypeError(...)`. Note that tests defining classes inside test functions register them too: clean up or use unique keys.</details>
<details><summary>Hint 3</summary>`hasattr(cls, "file_extension")` inside the hook.</details>

### Expert stretch goals (optional)
1. Write a `LoggedAttribute` descriptor that logs every change with the old and new value.
2. Re-implement `cached_property` yourself (about 10 lines) and test that it computes once.
3. Read `dataclasses.py` in the standard library (`import dataclasses; dataclasses.__file__`) and find where it reads class annotations.

---

## Self-check (tick honestly before saying "done")
- [ ] I can explain what a descriptor is and write one **without looking at this page**.
- [ ] I know the lookup order: data descriptor, instance dict, non-data descriptor.
- [ ] I can explain why methods, `property` and `cached_property` behave as they do.
- [ ] I can build a registry with `__init_subclass__`.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 54: `ExitStack` and advanced itertools](day-54-exitstack-itertools.md)
