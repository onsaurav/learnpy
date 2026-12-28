# Day 11: The `collections` Module

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1, and `most_common` and `deque` in Level 2 |
| 2 | Rest of Level 2, Drill 1, Level 3, then Drill 2 if time allows |

**Today you will:**
- Count things in one line with `Counter`.
- Group things without `setdefault`, using `defaultdict`.
- Work quickly at both ends of a sequence with `deque`.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–10, answer before opening)
1. Write the counting pattern and the grouping pattern with a plain dict (Day 04).
2. Which list operations get slow on a long list?
3. How do you sort a dict's items by value, highest first?
4. What does `re.findall(r"\w+", "a b")` give?
5. Which method converts a datetime to another time zone?

<details><summary>Answers</summary>

1. `d[k] = d.get(k, 0) + 1` and `d.setdefault(k, []).append(v)`
2. `insert(0, x)`, `pop(0)` and `x in items`.
3. `sorted(d.items(), key=lambda p: p[1], reverse=True)`
4. `['a', 'b']`
5. `astimezone`
</details>

---

## Level 1: Beginner: counting and grouping

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Module** | A file of ready-made code you can import. `collections` comes with Python. |
| **Subclass** | A special version of a type. It can do everything the original can, and more. |
| **Queue** | A line of things: first in, first out. |

### Step 1: Count with `Counter`
```python
from collections import Counter, defaultdict, deque, namedtuple, ChainMap
votes = Counter(["red", "blue", "red"])
```
| Type this | You should see |
|---|---|
| `votes` | `Counter({'red': 2, 'blue': 1})` |
| `votes["red"]` | `2` |
| `votes["green"]` | `0` |

A missing key gives `0`, not a `KeyError`. A `Counter` is a dict, so `.items()`, `in` and `len` all work.

### Step 2: Count anything you can loop over
| Type this | You should see |
|---|---|
| `Counter("banana")["a"]` | `3` |
| `Counter(len(w) for w in ["fig", "pear", "kiwi"])[4]` | `2` |

### Step 3: Group with `defaultdict`
```python
groups = defaultdict(list)
for word in ["ant", "bee", "ape"]:
    groups[word[0]].append(word)
```
| Type this | You should see |
|---|---|
| `dict(groups)` | `{'a': ['ant', 'ape'], 'b': ['bee']}` |

You give it a **function**, here `list`. When a key is missing, it calls that function to create the value.

> 🧠 Write `defaultdict(list)`, not `defaultdict(list())` and not `defaultdict([])`. It needs the function itself.

### Step 4: Other starting values
| Code | A missing key starts as |
|---|---|
| `defaultdict(list)` | `[]` |
| `defaultdict(int)` | `0` |
| `defaultdict(set)` | `set()` |

---

## Level 2: Intermediate: more tools

### The top N
| Type this | You should see |
|---|---|
| `Counter("banana").most_common(2)` | `[('a', 3), ('n', 2)]` |
| `Counter("banana").total()` | `6` |

`most_common()` without a number gives everything, highest first.

### Add and subtract counters
```python
stock = Counter(pen=5, pad=2)
sold = Counter(pen=2, pad=3)
```
| Type this | You should see |
|---|---|
| `stock + sold` | `Counter({'pen': 7, 'pad': 5})` |
| `stock - sold` | `Counter({'pen': 3})` |
| `sold <= stock` | `False` |

The `-` operator **drops** everything that is zero or below. The method `stock.subtract(sold)` changes `stock` and
keeps negative numbers.

### `deque`: fast at both ends
Say "deck". It's like a list that is quick at the front as well:
```python
line = deque(["ada", "bob"])
line.append("cid")
line.appendleft("zoe")
```
| Type this | You should see |
|---|---|
| `line.popleft()` | `'zoe'` |
| `line.pop()` | `'cid'` |
| `list(line)` | `['ada', 'bob']` |

### `deque(maxlen=n)`: remember only the last n
```python
recent = deque(maxlen=3)
for n in range(6):
    recent.append(n)
```
| Type this | You should see |
|---|---|
| `list(recent)` | `[3, 4, 5]` |

When it's full, adding at one end drops an element at the other end. It's perfect for "the last 10 log lines".

| Type this | You should see |
|---|---|
| `list(deque("abcdef", maxlen=2))` | `['e', 'f']` |

---

## Level 3: Advanced: names, layers and choices

### `namedtuple`: a tuple with field names
```python
Point = namedtuple("Point", ["x", "y"])
p = Point(3, y=4)
```
| Type this | You should see |
|---|---|
| `p` | `Point(x=3, y=4)` |
| `p.x` | `3` |
| `p[1]` | `4` |
| `p._replace(x=9)` | `Point(x=9, y=4)` |

It's still a tuple: immutable, and you can unpack it. The modern form has type hints:
```python
from typing import NamedTuple
class City(NamedTuple):
    name: str
    people: int = 0
```
| Type this | You should see |
|---|---|
| `City("Oslo")` | `City(name='Oslo', people=0)` |

### `ChainMap`: several dicts as one
```python
defaults = {"color": "blue", "size": 10}
user = {"color": "red"}
settings = ChainMap(user, defaults)
```
| Type this | You should see |
|---|---|
| `settings["color"]` | `'red'` |
| `settings["size"]` | `10` |

It looks in the first dict, then the next. Nothing is copied, so later changes to `defaults` are visible.
Writing always goes to the first dict.

### Reading a `defaultdict` creates keys
```python
seen = defaultdict(int)
value = seen["oops"]
```
| Type this | You should see |
|---|---|
| `dict(seen)` | `{'oops': 0}` |

Just **looking** added the key. Use `in` or `.get()` when you only want to check. When you're finished building it, turn it
into a plain dict with `dict(...)`, so later typos raise `KeyError` again.

### Which one do I choose?
| You need | Use |
|---|---|
| Counts | `Counter` |
| Groups | `defaultdict(list)` |
| A queue, or the last n | `deque` |
| A small fixed record | `NamedTuple`, or a dataclass (Day 18) |
| Layers of settings | `ChainMap` |
| Everything else | a plain `dict` or `list` |

---

## Level 4: Expert: professional notes
- **Why `deque` is fast at the front.** A list keeps its elements in one row, so removing the first moves all the others.
  A `deque` is a chain of small blocks, so both ends are cheap. The price: `d[i]` in the middle is slow, and slices don't work.
- **`deque` for threads:** `append` and `popleft` are safe to use from several threads. For real work queues, use `queue.Queue`.
- **How `defaultdict` works:** it has a `__missing__` method. Any dict subclass can define one, and `d[key]` calls it for a missing key.
- **`Counter` accepts negative and zero counts.** `+counts` (a plus in front) removes them.
- **`OrderedDict`** is rarely needed now, because dicts keep their order. It still has `move_to_end`, which helps for caches.
- **To subclass dict or list behaviour**, `UserDict` and `UserList` are safer than `dict` and `list`.

---

## Pitfalls
- **`Counter("red")`** counts letters. For one word, use `Counter(["red"])`.
- **`most_common` with ties** keeps the order in which elements first appeared. Sort yourself if you need alphabetical.
- **`defaultdict(0)`** raises `TypeError`. Use `defaultdict(int)`.
- **`stock - sold` hides shortages**, because negatives disappear. Compare with `<=` first, or use `subtract`.
- **`deque(3)`** is an error. Write `deque(maxlen=3)`.
- **Changing a `deque` while looping over it** raises `RuntimeError`.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Count | `Counter(items)` `.most_common(3)` `.total()` `+` `-` |
| Group | `groups = defaultdict(list)`, then `groups[k].append(v)` |
| Both ends | `append` `appendleft` `pop` `popleft` |
| Last n | `deque(maxlen=n)` `deque(items, maxlen=n)` |
| Record | `class City(NamedTuple):` with typed fields |
| Layers | `ChainMap(first, fallback)` |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. What does `list(Counter(a=2, b=1).elements())` give?
2. What does `d.rotate(1)` do to `d = deque([1, 2, 3])`?
3. Is `Counter(a=1) == Counter(a=1, b=0)` true?
4. What does `Point._fields` give? And `p._asdict()`?
5. What does `defaultdict(lambda: "?")["x"]` give?

<details><summary>Answers</summary>

1. `['a', 'a', 'b']`
2. `deque([3, 1, 2])`. The last element moved to the front.
3. `True`. Missing counts are treated as zero.
4. `('x', 'y')` and `{'x': 3, 'y': 4}`
5. `'?'`. Any function without parameters works.
</details>

---

## Drills (write every line yourself, no copy-paste)

Create the folder `practice/day11/`. You may type the sample **data** as shown. All the logic is yours.

### Drill 1: Beginner: `practice/day11/log_counts.py`
**Goal:** count and group log events.
```python
events = [("INFO", "auth"), ("ERROR", "payments"), ("INFO", "auth"),
          ("WARNING", "search"), ("ERROR", "auth"), ("INFO", "search")]
```
Print exactly:
```
INFO     3
ERROR    2
WARNING  1
--
auth: INFO, INFO, ERROR
payments: ERROR
search: WARNING, INFO
--
Busiest service: auth (3)
```
**Requirements:** use `Counter` and `defaultdict`. No `get` and no `setdefault`.

<details><summary>Hint 1</summary>You need two counters: one for levels, one for services. Each takes a generator expression.</details>
<details><summary>Hint 2</summary>The top part is already in the order that `most_common()` gives.</details>
<details><summary>Hint 3</summary>`most_common(1)` gives a list with one pair in it. Unpack it, or use index `[0]`.</details>

### Drill 2: Intermediate: `practice/day11/spikes.py`
**Goal:** a moving average that spots sudden jumps.
```python
values = [10, 12, 11, 30, 13]
```
For each value, show the average of the last 3 values (including this one). Mark it `SPIKE` if it's more than 1.5 times
the average of the window **before** it was added. Print exactly:
```
10  avg 10.0
12  avg 11.0
11  avg 11.0
30  avg 17.7  SPIKE
13  avg 18.0
```
**Requirements:** a `deque` with `maxlen`. The window size and the limit are parameters of a function. The first value is never a spike.

<details><summary>Hint 1</summary>`sum` and `len` work on a deque. At the start, the window has fewer than 3 values.</details>
<details><summary>Hint 2</summary>The order matters: compare with the old window first, then append, then compute the new average.</details>
<details><summary>Hint 3</summary>An empty deque is falsy. That solves the "first value" rule and avoids dividing by zero.</details>

### Drill 3: Advanced: `practice/day11/warehouse.py`
**Goal:** ship orders from limited stock.
```python
stock = Counter(pen=5, pad=2, ink=1)
queue = deque([("ada", Counter(pen=2, pad=1)), ("bob", Counter(pad=2)), ("cid", Counter(pen=3, ink=1))])
```
Work through the queue from the front. Ship an order only if **everything** in it is available. Print exactly:
```
ada: shipped
bob: short of pad x1
cid: shipped
Left: pad x1
Waiting: bob
```
**Requirements:** an order that can't be shipped goes into a waiting list, and the stock stays unchanged. Use counter operators, not loops over items, to check and to subtract.

<details><summary>Hint 1</summary>One comparison operator answers "does the stock cover this order?".</details>
<details><summary>Hint 2</summary>`order - stock` keeps only what is above zero. That is exactly the shortage.</details>
<details><summary>Hint 3</summary>`while queue:` with `popleft()` runs until the queue is empty.</details>

### Expert stretch goals (optional)
1. Write a small cache that keeps only the 3 most recently used results, with `OrderedDict` and `move_to_end`.
2. Compare `list.pop(0)` and `deque.popleft()` on 100,000 elements with `timeit`.
3. Write a dict subclass with `__missing__` that returns the key itself, and use it with `str.format_map`.

---

## Self-check (tick honestly before saying "done")
- [ ] I can count and group **without looking at this page**.
- [ ] I know what happens when I read a missing key from a `defaultdict`.
- [ ] I can explain when a `deque` beats a list.
- [ ] I can keep the last n items in one line.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)
