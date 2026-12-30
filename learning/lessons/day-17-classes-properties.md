# Day 17: Classes, `self`, `@property` & Inheritance

**Time:** 3 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up and Level 1 |
| 2 | Level 2 and Drill 1 |
| 3 | Level 3, then Drill 2 if time allows |

**Today you will:**
- Write classes that hold data and behaviour together.
- Protect your data with `@property`, so bad values can't get in.
- Build one class on top of another with inheritance and `super()`.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–16, answer before opening)
1. What does `@wraps(func)` keep for a decorated function?
2. What does `if __name__ == "__main__":` protect?
3. What does `nonlocal count` let an inner function do?
4. Which `collections` type gives you a default value for missing keys?
5. What does `raise ValueError("bad") from error` add to the traceback?

<details><summary>Answers</summary>

1. Its name, docstring and other details, so it doesn't look like `wrapper`.
2. Code that should run only when the file is run directly, not when it's imported.
3. Change a name that belongs to the outer function.
4. `defaultdict`
5. It shows the original error as the cause ("The above exception was the direct cause…").
</details>

---

## Level 1: Beginner: your first class

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Class** | A blueprint. It describes what data an object holds and what it can do. |
| **Object / instance** | One thing built from the blueprint. `Account("Ada")` is an instance of `Account`. |
| **Attribute** | A name stored on an object: `account.owner`. |
| **Method** | A function defined inside a class. It works on one object. |
| **`self`** | The object a method is working on. Python passes it in for you. |
| **`__init__`** | The method that sets up a new object. It runs once, when you create it. |

### Step 1: Define and create
```python
class Account:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self.balance = balance
```
| Type this | You should see |
|---|---|
| `a = Account("Ada", 100)` | nothing |
| `a.owner` | `'Ada'` |
| `a.balance` | `100` |
| `type(a)` | `<class '__main__.Account'>` |
| `isinstance(a, Account)` | `True` |

`Account("Ada", 100)` creates an empty object, then calls `__init__(that_object, "Ada", 100)`.
Inside `__init__`, `self` **is** that new object. `self.owner = owner` stores the value on it.

### Step 2: Add a method
```python
class Account:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self.balance = balance

    def deposit(self, amount):
        self.balance += amount
        return self.balance
```
| Type this | You should see |
|---|---|
| `a = Account("Ada")` | nothing |
| `a.deposit(50)` | `50` |
| `a.deposit(25)` | `75` |
| `Account.deposit(a, 5)` | `80` |

> 🧠 `a.deposit(50)` is a shortcut for `Account.deposit(a, 50)`. That's where `self` comes from.
> You **always** write `self` as the first parameter of a normal method.

### Step 3: Each object has its own data
| Type this | You should see |
|---|---|
| `b = Account("Bob")` | nothing |
| `b.balance` | `0` |
| `vars(a)` | `{'owner': 'Ada', 'balance': 80}` |

`vars(obj)` (Day 01) shows the object's own attributes as a dict. That's literally how they're stored.

### Step 4: Class attributes are shared
```python
class Account:
    bank_name = "PyBank"          # class attribute: one copy, shared by all
    def __init__(self, owner):
        self.owner = owner        # instance attribute: one per object
```
| Type this | You should see |
|---|---|
| `Account("Ada").bank_name` | `'PyBank'` |
| `Account.bank_name` | `'PyBank'` |

When Python looks up `obj.name`, it checks the object first, then its class.

---

## Level 2: Intermediate: properties and naming

### The underscore convention
| Name | Meaning |
|---|---|
| `balance` | Public. Anyone may read and write it. |
| `_balance` | Internal. "Please don't touch it from outside." Nothing stops you, it's a polite signal. |
| `__balance` | Name mangling: Python renames it to `_Account__balance`. Rarely needed. |

### Step 1: The problem
With a plain attribute, nothing stops `a.balance = -1000`. You want a check, but you don't want
callers to change from `a.balance` to `a.get_balance()`.

### Step 2: `@property` gives you a check behind a normal-looking attribute
```python
class Account:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self.balance = balance        # goes through the setter below!

    @property
    def balance(self):
        return self._balance

    @balance.setter
    def balance(self, value):
        if value < 0:
            raise ValueError("balance can't be negative")
        self._balance = value
```
| Type this | You should see |
|---|---|
| `a = Account("Ada", 10)` | nothing |
| `a.balance` | `10` (runs the getter) |
| `a.balance = 50` | nothing (runs the setter) |
| `a.balance = -1` | `ValueError: balance can't be negative` |
| `Account("Bob", -5)` | the same `ValueError`, because `__init__` uses the setter too |

How it fits together:
1. `@property` turns `balance()` into the **getter**. Reading `a.balance` calls it, with no brackets.
2. `@balance.setter` adds the **setter**. Writing `a.balance = x` calls it.
3. The real value lives in `_balance` (with underscore). The property is the door in front of it.

### Step 3: Computed properties (read-only)
```python
    @property
    def is_rich(self):
        return self.balance >= 1_000_000
```
`a.is_rich` is calculated every time you read it. With no setter, `a.is_rich = True` raises
`AttributeError`. `1_000_000` is just `1000000` with readable underscores.

### Step 4: A good `__repr__`
```python
    def __repr__(self):
        return f"Account(owner={self.owner!r}, balance={self.balance!r})"
```
Now the REPL shows `Account(owner='Ada', balance=10)` instead of `<__main__.Account object at 0x...>`.
`!r` adds quotes to text (Day 02). Day 19 covers `__repr__` and friends in depth.

### `@classmethod`: another way to create objects
```python
    @classmethod
    def from_text(cls, text):
        owner, amount = text.split(":")
        return cls(owner, int(amount))
```
| Type this | You should see |
|---|---|
| `Account.from_text("Ada:30")` | `Account(owner='Ada', balance=30)` |

A class method receives the **class** (`cls`), not an object. Its main use is an
"alternative constructor": a second way to build an object, from text, a dict or a file.

### `@staticmethod`: a plain function that lives in the class
```python
    @staticmethod
    def is_valid_owner(name):
        return bool(name.strip())
```
No `self`, no `cls`. Use it rarely, only when the function clearly belongs with the class.

---

## Level 3: Advanced: inheritance and `super()`

### Step 1: A subclass reuses everything from its parent
```python
class SavingsAccount(Account):
    def __init__(self, owner, balance=0, rate=0.02):
        super().__init__(owner, balance)   # let the parent set up its part
        self.rate = rate

    def add_interest(self):
        self.deposit(self.balance * self.rate)
```
| Type this | You should see |
|---|---|
| `s = SavingsAccount("Ada", 100)` | nothing |
| `s.add_interest(); s.balance` | `102.0` |
| `isinstance(s, Account)` | `True` |
| `issubclass(SavingsAccount, Account)` | `True` |

- `class SavingsAccount(Account):` means "a SavingsAccount **is an** Account, plus more".
- `super().__init__(...)` calls the parent's `__init__`, so you don't repeat its code.
- The subclass gets `deposit`, `balance` and the property check for free.

### Step 2: Overriding a method
```python
class LimitedAccount(Account):
    def deposit(self, amount):
        if amount > 1000:
            raise ValueError("limit is 1000")
        return super().deposit(amount)
```
The subclass replaces `deposit`, then calls the parent's version with `super()` for the normal work.

### Step 3: Method Resolution Order (MRO)
| Type this | You should see |
|---|---|
| `SavingsAccount.__mro__` | `(SavingsAccount, Account, object)` |

When you call `s.deposit(...)`, Python searches the classes **in this order** and uses the first match.
Every class ends with `object`, the root of everything.

### Step 4: Composition: often better than inheritance
Inheritance means "is a". Composition means "has a":
```python
class Customer:
    def __init__(self, name):
        self.name = name
        self.accounts = []        # a Customer HAS accounts
```
> 🧠 Rule of thumb: use inheritance only for a real "is a" relationship, and keep it to one or two levels.
> For everything else, put objects inside other objects.

---

## Level 4: Expert: professional notes
- **Multiple inheritance** is allowed: `class C(A, B):`. The MRO (C3 linearisation) decides the order.
  `super()` follows the MRO, not just "the parent". That's how mixins cooperate.
- **Mixins** are small classes that add one feature (`class JsonMixin: def to_json(self): ...`).
  They're meant to be combined, never used alone.
- **Properties cost a function call** on every access. That's fine almost always. Don't make expensive work
  look cheap: if a property does I/O or heavy maths, make it a method so callers see the cost.
- **`functools.cached_property`** computes once per object, then stores the result. Good for expensive,
  never-changing values.
- **`__slots__`** fixes the allowed attribute names and saves memory (Day 55). Dataclasses can generate it (Day 18).
- **Don't write getters/setters by default.** Start with a plain attribute. Change it to a property later,
  only when you need a check. Callers don't have to change, which is the whole point of properties.
- `typing.Self` is the return type for methods that return `cls(...)` or `self`.

---

## Pitfalls
- **Forgetting `self`** in `def deposit(amount):` gives `TypeError: takes 1 positional argument but 2 were given`.
- **Writing `self.balance = value` inside the `balance` setter** calls the setter again, forever:
  `RecursionError`. Store into `self._balance`.
- **A mutable class attribute** (`items = []` at class level) is shared by **all** objects. Create lists in `__init__`.
- **Forgetting `super().__init__(...)`** in a subclass: the parent's attributes never get set, and you get
  `AttributeError` later.
- **`@property` on a method with parameters** doesn't work. A getter takes only `self`.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Define | `class Name:` · `def __init__(self, ...):` · `self.x = x` |
| Create / use | `obj = Name(...)` · `obj.method()` = `Name.method(obj)` |
| Shared vs own | class attribute (in class body) vs instance attribute (`self.x` in `__init__`) |
| Property | `@property def x(self)` · `@x.setter def x(self, value)` · store in `self._x` |
| Constructors | `@classmethod def from_text(cls, text): return cls(...)` |
| Inheritance | `class Child(Parent):` · `super().__init__(...)` · `Child.__mro__` |
| Checks | `isinstance(obj, Cls)` · `issubclass(Child, Parent)` · `vars(obj)` |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. Create two `Account` objects and compare `a == b` when they have the same owner and balance. Why `False`?
2. What does `Account.balance` (on the class, not an object) show?
3. After `a.bank_name = "Other"`, what is `Account.bank_name`? What does `vars(a)` show now?
4. What does `help(Account)` show? Where do your docstrings appear?
5. What does `dir(a)` contain that you didn't write yourself?

<details><summary>Answers</summary>

1. By default `==` compares identity (same object). You'll fix this on Day 18 (dataclasses) or Day 19 (`__eq__`).
2. `<property object at 0x...>`: the property itself, because there is no object to run it on.
3. `Account.bank_name` is still `'PyBank'`. Assigning on the object creates a new instance attribute that hides the class one. `vars(a)` now includes `bank_name`.
4. The class, its methods and their docstrings, plus everything inherited from `object`.
5. Many dunder names inherited from `object`: `__init__`, `__repr__`, `__eq__`, `__dict__`, and more.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/day17/`. All the logic is yours.

### Drill 1: Beginner: `practice/day17/bank_account.py`
**Goal:** an account that can never go below zero.

1. `BankAccount(owner, balance=0)` with a `balance` property that rejects negative values.
2. Methods `deposit(amount)` and `withdraw(amount)`. Both reject amounts of 0 or less.
   `withdraw` more than the balance raises `ValueError("insufficient funds")`.
3. A `__repr__`.

Print exactly:
```
BankAccount(owner='Ada', balance=100)
after deposit: 150
after withdraw: 120
error: insufficient funds
error: amount must be positive
```

<details><summary>Hint 1</summary>Let `__init__` assign `self.balance = balance`, so the setter also checks the starting value.</details>
<details><summary>Hint 2</summary>`withdraw` can do `self.balance -= amount` after its own checks. The property setter is the last line of defence.</details>
<details><summary>Hint 3</summary>Wrap each failing call in `try` / `except ValueError as error:` and print `f"error: {error}"`.</details>

### Drill 2: Intermediate: `practice/day17/shapes.py`
**Goal:** a small family of classes that share one parent.

1. A parent `Shape` with a `name` attribute and a method `describe()` that returns
   `f"{name}: area {area:.2f}"`. The parent's `area()` raises `NotImplementedError`.
2. Subclasses `Rectangle(width, height)`, `Square(side)` (a Square **is a** Rectangle) and `Circle(radius)`.
3. `Rectangle.from_text("3x4")` creates a rectangle from text (a `@classmethod`).

Create the shapes `Rectangle.from_text("3x4")`, `Circle(1)` and `Square(2)`, in that order.
Print them sorted by area, largest first. Print exactly:
```
Rectangle: area 12.00
Square: area 4.00
Circle: area 3.14
```

<details><summary>Hint 1</summary>`Square.__init__` only needs to call `super().__init__(side, side)`.</details>
<details><summary>Hint 2</summary>`math.pi` is in the `math` module. `sorted(..., key=..., reverse=True)` from Day 03.</details>
<details><summary>Hint 3</summary>Each subclass sets its `name`. A class attribute `name = "Circle"` is enough, or use `type(self).__name__` in the parent.</details>

### Drill 3: Advanced: `practice/day17/subscription.py`
**Goal:** a subscription with computed status.

`Subscription(plan, start: date, months: int)`:
1. `plan` must be one of `"basic"`, `"pro"`, `"team"` (checked by a property setter).
2. Read-only properties: `end` (the start plus the months; use the same day number, or the last day of the month
   if it doesn't exist), `days_left` (from `date.today()`, never negative), and `status`: `"active"`, `"expiring"`
   (7 days or less left) or `"expired"`.
3. `renew(months)` extends the subscription.
4. `Subscription.from_dict({"plan": "pro", "start": "2026-01-31", "months": 1})` (a class method).

Test with a start of `2026-01-31` and 1 month: `end` must be `2026-02-28`.

<details><summary>Hint 1</summary>`date.fromisoformat` from Day 10. For the month maths, work with `year * 12 + month - 1`.</details>
<details><summary>Hint 2</summary>`calendar.monthrange(year, month)[1]` gives the number of days in a month.</details>
<details><summary>Hint 3</summary>To make `status` testable, let the class accept an optional `today` date, or a function that returns today.</details>

### Expert stretch goals (optional)
1. Add `cached_property` for something expensive and show, with a `print`, that it runs once.
2. Write a `JsonMixin` with `to_json()` that works for any class using `vars(self)`, and mix it into `BankAccount`.
3. Build a diamond (`class D(B, C)`, both from `A`) where every `__init__` calls `super().__init__()`. Print the MRO and the order the `__init__`s run.

---

## Self-check (tick honestly before saying "done")
- [ ] I can explain what `self` is and where it comes from.
- [ ] I can write a property with a setter **without looking at this page**.
- [ ] I know the difference between a class attribute and an instance attribute.
- [ ] I can write a `@classmethod` alternative constructor.
- [ ] I can call a parent's method with `super()` and read an MRO.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 18: Dataclasses](day-18-dataclasses.md)
