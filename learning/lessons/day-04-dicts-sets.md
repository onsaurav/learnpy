# Day 04: Dicts & Sets

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1, and looping and grouping in Level 2 |
| 2 | Merging and set operations, Drill 1, Level 3, then Drill 2 if time allows |

**Today you will:**
- Look things up by name instead of by position, with a dict.
- Remove repeats and compare groups, with a set.
- Learn which objects can be used as a key, and why.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–03, answer before opening)
1. What does `items.sort()` return?
2. After `b = a` (a list), you run `b.append(1)`. What happens to `a`?
3. What does `first, *rest = [1, 2, 3]` put in `rest`?
4. What does `"k=v".partition("=")` give?
5. How do you write a tuple with one element?

<details><summary>Answers</summary>

1. `None`. It changes the list in place.
2. `a` changes too. Both names point to the same list.
3. `[2, 3]`
4. `('k', '=', 'v')`
5. `(5,)`
</details>

---

## Level 1: Beginner: what dicts and sets are

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Dict** | A collection of pairs. You look up a **key** and get its **value**. |
| **Key** | The name you look up. Each key appears only once. |
| **Value** | What is stored under the key. It can be anything. |
| **Set** | A collection with no repeats and no positions. |

### Step 1: Make a dict and look something up
```python
ages = {"ada": 36, "bob": 25}
```
| Type this | You should see |
|---|---|
| `ages["ada"]` | `36` |
| `len(ages)` | `2` |
| `"bob" in ages` | `True` |
| `36 in ages` | `False` |

`in` checks the **keys**, not the values.

### Step 2: Look up a key that isn't there
Type `ages["zed"]`. ✅ You should see `KeyError: 'zed'`.

`get` is the gentle version:

| Type this | You should see |
|---|---|
| `ages.get("zed", 0)` | `0` |
| `ages.get("ada", 0)` | `36` |

Without the second argument, `get` gives `None` for a missing key.

> 🧠 Use `d[key]` when the key **must** be there. An error is then useful. Use `get` when missing is normal.

### Step 3: Add, change and remove
```python
ages["cid"] = 41
ages["bob"] = 26
del ages["ada"]
```
✅ Type `ages`. You see `{'bob': 26, 'cid': 41}`.
The same line of code adds a new key or replaces the value of an old one.

`ages.pop("bob")` removes a key **and gives back its value**. `ages.pop("bob", None)` never fails.

### Step 4: Make a set
```python
tags = {"red", "blue", "red"}
```
| Type this | You should see |
|---|---|
| `len(tags)` | `2` |
| `"blue" in tags` | `True` |
| `sorted(tags)` | `['blue', 'red']` |

The repeat is gone. A set has no order, so sort it when you print it.

Change a set with `tags.add("green")`, `tags.discard("red")` (never fails) or `tags.remove("red")`
(`KeyError` if missing).

> 🧠 `{}` is an empty **dict**. An empty set is `set()`.

---

## Level 2: Intermediate: everyday patterns

### Looping over a dict
```python
stock = {"pen": 5, "pad": 2}
for item, count in stock.items():
    print(f"{item}: {count}")
```
| Loop over | You get |
|---|---|
| `stock` | The keys |
| `stock.values()` | The values |
| `stock.items()` | `(key, value)` tuples, ready to unpack (Day 03) |

### Counting with `get`
```python
counts: dict[str, int] = {}
for letter in "banana":
    counts[letter] = counts.get(letter, 0) + 1
```
✅ `counts` is `{'b': 1, 'a': 3, 'n': 2}`.
Read it as "the old count, or 0 if there isn't one, plus 1".

### Grouping with `setdefault`
`setdefault(key, default)` returns the value. If the key is missing, it stores the default first.
```python
groups: dict[str, list[str]] = {}
for word in ["ant", "bee", "ape"]:
    groups.setdefault(word[0], []).append(word)
```
✅ `groups` is `{'a': ['ant', 'ape'], 'b': ['bee']}`.

(Day 11 shows `Counter` and `defaultdict`, which make both patterns shorter.)

### Merging dicts
| Type this | You should see |
|---|---|
| `{"a": 1, "b": 2} \| {"b": 9}` | `{'a': 1, 'b': 9}` |
| `{**{"a": 1}, "c": 3}` | `{'a': 1, 'c': 3}` |

The right side wins. `|` makes a new dict. `d.update(other)` or `d |= other` changes `d`.

### Set operations
```python
old = {"a", "b", "c"}
new = {"b", "c", "d"}
```
| Type this | You should see | Meaning |
|---|---|---|
| `sorted(old & new)` | `['b', 'c']` | In both |
| `sorted(old \| new)` | `['a', 'b', 'c', 'd']` | In either |
| `sorted(new - old)` | `['d']` | Only in `new` |
| `sorted(old ^ new)` | `['a', 'd']` | In exactly one |
| `{"a"} <= old` | `True` | Is every element also in `old`? |

### Building a dict from pairs
| Type this | You should see |
|---|---|
| `dict([("a", 1), ("b", 2)])` | `{'a': 1, 'b': 2}` |
| `dict(a=1, b=2)` | `{'a': 1, 'b': 2}` |

---

## Level 3: Advanced: keys, order and views

### What can be a key?
A key must be **hashable**. That means Python can compute a fixed number (a **hash**) from it, and that
number never changes. The same rule applies to elements of a set.

| Hashable | Not hashable |
|---|---|
| `str`, `int`, `float`, `bool`, `None` | `list`, `dict`, `set` |
| A tuple of hashable things | A tuple containing a list |

Type `{[1, 2]: "x"}`. ✅ You see a `TypeError` that includes `unhashable type: 'list'`.
Use a tuple instead: `{(1, 2): "x"}`. For a set as a key, use `frozenset`.

### Equal keys are the same key
`1`, `1.0` and `True` are equal and have the same hash:

| Type this | You should see |
|---|---|
| `{1: "a", True: "b"}` | `{1: 'b'}` |

### Order
Dicts keep **insertion order**. Changing a value doesn't move the key.
Two dicts are equal if they hold the same pairs, in any order:

| Type this | You should see |
|---|---|
| `{"a": 1, "b": 2} == {"b": 2, "a": 1}` | `True` |

### Views are live
`d.keys()`, `d.values()` and `d.items()` return **views**. A view is a window onto the dict, not a copy:
```python
d = {"a": 1}
keys = d.keys()
d["b"] = 2
```
✅ `list(keys)` is `['a', 'b']`. Key views also support `&`, `|` and `-`, just like sets.

### Sorting a dict
```python
prices = {"pen": 3, "ink": 9, "pad": 5}
by_price = dict(sorted(prices.items(), key=lambda pair: pair[1]))
```
✅ `by_price` is `{'pen': 3, 'pad': 5, 'ink': 9}`.

---

## Level 4: Expert: professional notes
- **Why lookups are fast.** A dict is a **hash table**. The key's hash tells Python which slot to check, so
  a lookup takes about the same time for 10 keys or 10 million. A list must check each element in turn.
- **Hashes of strings change between runs.** That's a security feature. It's why set order can differ
  each time you run a program. Never rely on it.
- **A mutable key would get lost.** If its hash changed after it was stored, Python would look in the wrong slot.
- **`dict.fromkeys(items)`** removes repeats **and keeps order**: `list(dict.fromkeys(items))`.
- **`dict.fromkeys(keys, [])`** shares one list between all keys. That's aliasing again (Day 03).
- **For a dict with fixed, known keys**, a dataclass (Day 18) or `TypedDict` (Day 20) is usually clearer.

---

## Pitfalls
- **Changing the size of a dict while looping over it** raises `RuntimeError`. Loop over `list(d)` instead.
- **`d.get(key)` hides mistakes.** A typo in the key gives `None`, and the error appears much later.
- **`if d.get("count"):`** is false for a missing key **and** for `0`. Use `if "count" in d:`.
- **`set("abc")`** makes 3 elements. For one string, write `{"abc"}`.
- **`x in big_list`** inside a loop is slow. Convert the list to a set once, before the loop.
- **`d.copy()` is shallow**, just like a list copy.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Read | `d[k]` `d.get(k, default)` `k in d` |
| Change | `d[k] = v` `d.update(other)` `del d[k]` `d.pop(k, None)` |
| Loop | `for k, v in d.items():` |
| Count | `d[k] = d.get(k, 0) + 1` |
| Group | `d.setdefault(k, []).append(v)` |
| Merge | `a \| b` (right side wins) |
| Set | `add` `discard` `&` `\|` `-` `^` `<=`, empty: `set()` |
| Unique, in order | `list(dict.fromkeys(items))` |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. What does `ages.popitem()` remove: the first pair or the last?
2. What does `list({"a": 1, "b": 2})` give?
3. What is `hash("a") == hash("a")`? What about `hash([1])`?
4. How do `{1, 2}.isdisjoint({3})` and `{1, 2} & {3}` relate?
5. What does the REPL show for `{"a": 1}.get("b")`? Why?

<details><summary>Answers</summary>

1. The last pair added.
2. `['a', 'b']`. Looping over a dict gives keys.
3. `True`. The second raises `TypeError: unhashable type: 'list'`.
4. `isdisjoint` is `True` exactly when `&` gives an empty set.
5. Nothing. The result is `None`, and the REPL doesn't show `None`.
</details>

---

## Drills (write every line yourself, no copy-paste)

Create the folder `practice/day04/`. You may type the sample **data** as shown. All the logic is yours.

### Drill 1: Beginner: `practice/day04/stock_diff.py`
**Goal:** compare two stock lists.
```python
old = {"apple": 10, "banana": 5, "cherry": 7}
new = {"apple": 12, "banana": 5, "date": 3}
```
Print exactly:
```
Added:     date
Removed:   cherry
Changed:   apple 10 -> 12
Unchanged: banana
```
**Requirements:** it must work for any two dicts. If several items fit one line, separate them with `, ` in alphabetical order.

<details><summary>Hint 1</summary>"Added" means: a key in `new` that isn't in `old`. Which set operation is that?</details>
<details><summary>Hint 2</summary>`old.keys()` supports set operations directly. For the items in both, compare the two values.</details>
<details><summary>Hint 3</summary>Collect the changed and unchanged items in two lists while looping over the sorted shared keys. Then use `", ".join(...)`.</details>

### Drill 2: Intermediate: `practice/day04/group_orders.py`
**Goal:** total up orders per customer and item.
```python
orders = [("ada", "pen", 3), ("bob", "pad", 1), ("ada", "pad", 2), ("ada", "pen", 4), ("cid", "ink", 1)]
```
Print exactly:
```
ada: pad=2, pen=7 (total 9)
bob: pad=1 (total 1)
cid: ink=1 (total 1)
All items: ink, pad, pen
Most units: ada
```
**Requirements:** build one dict shaped like `{"ada": {"pen": 7, "pad": 2}, ...}`, looping over `orders` only once.
Don't use `Counter` or `defaultdict` yet.

<details><summary>Hint 1</summary>This is the grouping pattern and the counting pattern together.</details>
<details><summary>Hint 2</summary>`setdefault(customer, {})` gives you the inner dict. Then count inside it.</details>
<details><summary>Hint 3</summary>For "most units", `max` accepts a `key=`, just like `sorted`. The key is the sum of one customer's values.</details>

### Drill 3: Advanced: `practice/day04/settings_merge.py`
**Goal:** merge nested settings, where `|` isn't enough.
```python
base = {"db": {"host": "localhost", "port": 5432}, "debug": False, "tags": ["a"]}
override = {"db": {"port": 6000}, "debug": True}
```
1. `merge(base, override)` returns a new dict. If both sides have a dict under the same key, merge those too, at any depth.
2. `flatten(settings)` returns a flat dict with dotted keys, like `"db.port"`.

Print exactly:
```
db.host    'localhost'
db.port    6000
debug      True
tags       ['a']
base unchanged: True
db.host lost with |: True
```
The last line shows that plain `base | override` loses `db.host`.

<details><summary>Hint 1</summary>`isinstance(value, dict)` tells you whether to go one level deeper.</details>
<details><summary>Hint 2</summary>Both functions can call themselves for the inner dicts. That's called recursion.</details>
<details><summary>Hint 3</summary>`flatten` can take a second parameter with a default, `prefix=""`, holding the path so far. To check "unchanged", make a deep copy before merging.</details>

### Expert stretch goals (optional)
1. Write `invert(d)` that swaps keys and values, and collects keys in a list when values repeat.
2. Time `x in items` for a list and a set of 1,000,000 numbers, with `timeit`.
3. Find all groups of anagrams in a word list. Think about what makes a good dict key here.

---

## Self-check (tick honestly before saying "done")
- [ ] I can explain when to use `d[key]` and when to use `d.get(key)`.
- [ ] I can write the counting and grouping patterns **without looking at this page**.
- [ ] I know what `&`, `|` and `-` do with sets.
- [ ] I can explain why a list can't be a dict key.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)
