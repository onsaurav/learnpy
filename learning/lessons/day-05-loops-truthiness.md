# Day 05: Pythonic Loops & Truthiness

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1, and `enumerate` and `zip` in Level 2 |
| 2 | Rest of Level 2, Drill 1, Level 3, then Drill 2 if time allows |

**Today you will:**
- Loop directly over things instead of over index numbers.
- Learn what Python treats as true or false.
- Replace many small loops with `any`, `all`, `min` and `max`.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–04, answer before opening)
1. How do you loop over keys and values of a dict together?
2. What does `d.get("x", 0)` do?
3. Write the counting pattern for a dict.
4. What does `{1, 2, 3} - {2}` give?
5. What does `f"{5:+}"` give?

<details><summary>Answers</summary>

1. `for key, value in d.items():`
2. Gives the value for `"x"`, or `0` if the key is missing.
3. `d[k] = d.get(k, 0) + 1`
4. `{1, 3}`
5. `'+5'`
</details>

---

## Level 1: Beginner: loops and true/false

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Iterable** | Anything you can loop over: a string, list, dict, set, file… |
| **Truthy / falsy** | Whether a value counts as true or false in an `if`. |
| **Block** | The indented lines under a `for`, `while` or `if`. |

### Step 1: Loop over things, not numbers
In the REPL, type this. Press Enter on an empty line to run it:
```python
for color in ["red", "blue"]:
    print(color)
```
✅ You see `red`, then `blue`.

### Step 2: Count with `range`
| Type this | You should see |
|---|---|
| `list(range(3))` | `[0, 1, 2]` |
| `list(range(1, 4))` | `[1, 2, 3]` |
| `list(range(0, 10, 5))` | `[0, 5]` |

`range` follows the slice rule: the stop is not included.

### Step 3: Stop early or skip
- `break` leaves the loop completely.
- `continue` skips to the next round.
```python
for n in range(10):
    if n == 1:
        continue
    if n == 4:
        break
    print(n)
```
✅ You see `0`, `2`, `3`.

### Step 4: `while`
A `while` loop runs as long as its condition is true. Use it when you don't know how many rounds you need.
```python
n = 100
while n > 10:
    n //= 2
```
✅ `n` is `6`. (`//` divides and drops the fraction.)

### Step 5: What counts as false?
| Type this | You should see |
|---|---|
| `bool(0)` | `False` |
| `bool("")` | `False` |
| `bool([])` | `False` |
| `bool(None)` | `False` |
| `bool("0")` | `True` |
| `bool([0])` | `True` |

> 🧠 Zero, empty and `None` are falsy. Everything else is truthy.

So write `if items:` instead of `if len(items) > 0:`, and `if not name:` instead of `if name == "":`.

---

## Level 2: Intermediate: the idiomatic tools

### `enumerate`: when you need the position too
```python
for number, color in enumerate(["red", "blue"], start=1):
    print(number, color)
```
✅ You see `1 red`, then `2 blue`. Never write `range(len(items))` just to get an index.

### `zip`: walk through several things together
| Type this | You should see |
|---|---|
| `list(zip("ab", [1, 2]))` | `[('a', 1), ('b', 2)]` |
| `list(zip("abc", [1]))` | `[('a', 1)]` |
| `dict(zip("ab", [1, 2]))` | `{'a': 1, 'b': 2}` |

The second row shows the danger: `zip` stops at the shortest and says nothing.
Use `zip(a, b, strict=True)` when the lengths should match. A mismatch then raises `ValueError`.

### `any` and `all`
| Type this | You should see |
|---|---|
| `any([0, 0, 3])` | `True` |
| `all([1, 2, 0])` | `False` |
| `any(n > 5 for n in [1, 9])` | `True` |
| `all(n > 0 for n in [1, 9])` | `True` |

The last two use a **generator expression** (Day 06). Read it as "n > 5, for each n in the list".

### `min`, `max` and `sum`
| Type this | You should see |
|---|---|
| `max(["fig", "banana"], key=len)` | `'banana'` |
| `min([], default=0)` | `0` |
| `sum([1, 2, 3])` | `6` |

Without `default=`, `max([])` raises `ValueError`.

### Other loop helpers
| Type this | You should see |
|---|---|
| `list(reversed([1, 2, 3]))` | `[3, 2, 1]` |
| `1 < 5 < 10` | `True` |
| `"yes" if 5 > 3 else "no"` | `'yes'` |

The last one is a **conditional expression**. It picks one of two values in a single line.

---

## Level 3: Advanced: the finer points

### `for … else`
The `else` block runs only if the loop finished **without** `break`. Read it as "no break".
```python
for n in [4, 6, 8]:
    if n % 2:
        break
else:
    print("no odd numbers")
```
✅ You see `no odd numbers`. This is useful when searching for something that may not exist.

### The walrus `:=`
`:=` gives a value a name **inside** an expression. It saves you from computing something twice:
```python
data = [1, 2, 3, 4, 5]
if (size := len(data)) > 3:
    print(f"{size} is too many")
```
✅ You see `5 is too many`. Put brackets around it. It's also good in `while` loops that fetch something each round.

### Don't change a list while looping over it
```python
nums = [1, 2, 2, 3]
for n in nums:
    if n == 2:
        nums.remove(n)
```
✅ `nums` is `[1, 2, 3]`. One `2` survived! After the removal everything moved left, so the loop
skipped an element. Build a new list, or loop over a copy: `for n in nums[:]:`.

### Leaving nested loops
`break` leaves only the inner loop. The clean way out of both is to put the loops in a function and `return`.

---

## Level 4: Expert: professional notes
- **`and` and `or` return one of their values**, not always `True` or `False`:

| Type this | You should see |
|---|---|
| `"" or "default"` | `'default'` |
| `"a" and "b"` | `'b'` |
| `0 or None` | `None` |

- **Short-circuit:** Python stops as soon as the answer is known. In `if user and user["name"]:`,
  the second part never runs when `user` is `None`.
- **`value or default` is wrong when `0` or `""` is valid.** Use `default if value is None else value`.
- **`any` and `all` also stop early.** `all([])` is `True`, because nothing breaks the rule.
- **`range` doesn't store its numbers.** `range(10**12)` uses almost no memory, and `in` on it is instant for ints.
- **Your own objects can decide their truthiness** with `__bool__` or `__len__` (Day 19).

---

## Pitfalls
- **`if x == True:`** is noise. Write `if x:`.
- **`if x:` when you mean "is not None"** treats `0` and `""` as missing.
- **`if color == "red" or "blue":`** is always true. Write `if color in {"red", "blue"}:`.
- **The loop name still exists after the loop**, holding the last value. If the loop never ran, it may not exist at all.
- **`zip` without `strict=True`** silently drops data.
- **A `zip` or `enumerate` result can be used only once.** Turn it into a list if you need it twice (Day 12 explains why).

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Position | `for i, x in enumerate(items, start=1):` |
| Together | `for a, b in zip(xs, ys, strict=True):` |
| Test | `any(cond for x in items)` `all(cond for x in items)` |
| Pick | `min(items, key=f)` `max(items, default=0)` |
| Falsy | `0` `0.0` `""` `[]` `{}` `set()` `None` `False` |
| No match found | `for … break … else:` |
| Name in an expression | `if (n := len(items)) > 3:` |
| Choose a value | `a if condition else b` |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. What does `all([])` give? And `any([])`?
2. What does `list(range(5, 0, -1))` give?
3. What error does `list(zip([1], [1, 2], strict=True))` raise?
4. What does `[] or {} or "x"` give?
5. What does `bool(" ")` give? How do you test for "empty or only spaces"?

<details><summary>Answers</summary>

1. `True` and `False`.
2. `[5, 4, 3, 2, 1]`
3. `ValueError: zip() argument 2 is longer than argument 1`
4. `'x'`, the first truthy value.
5. `True`, because it contains a character. Use `not text.strip()`.
</details>

---

## Drills (write every line yourself, no copy-paste)

Create the folder `practice/day05/`. You may type the sample **data** as shown. All the logic is yours.

### Drill 1: Beginner: `practice/day05/order_check.py`
**Goal:** find problems in order lines written as `name,quantity,price`.
```python
orders = ["pen,3,1.50", "pad,,2.00", ",1,4.00", "ink,-2,8.25", "cup,2,5.00"]
```
Print exactly:
```
Line 2: missing quantity
Line 3: missing name
Line 4: quantity must be above 0
3 problems in 5 lines
```
**Requirements:** use `enumerate`, unpacking and truthiness. No `range(len(...))`.

<details><summary>Hint 1</summary>Split each line and unpack it into three names. A missing part is an empty string.</details>
<details><summary>Hint 2</summary>Empty strings are falsy, so `if not name:` finds the gap. Check for "missing" before you convert to `int`.</details>
<details><summary>Hint 3</summary>Use `if` / `elif` for the checks. Collect each message in a list. Its length gives you the last line.</details>

### Drill 2: Intermediate: `practice/day05/sensors.py`
**Goal:** compare two sets of readings.
```python
names = ["north", "south", "east", "west"]
morning = [12.5, 19.0, 15.2, 9.8]
evening = [14.0, 17.5, 21.3, 9.8]
```
Print exactly:
```
1. north  12.5 -> 14.0   +1.5
2. south  19.0 -> 17.5   -1.5
3. east   15.2 -> 21.3   +6.1
4. west    9.8 ->  9.8   +0.0
Biggest change: east
All above zero: True
Any above 20: True
```
**Requirements:** a list of a different length must cause an error, not silently lose data. Use `max` with `key=`, plus `any` and `all`.

<details><summary>Hint 1</summary>You can combine the tools: `enumerate(zip(...), start=1)`.</details>
<details><summary>Hint 2</summary>Unpack in the loop with brackets: `for number, (name, before, after) in ...`.</details>
<details><summary>Hint 3</summary>A change of -6 is as big as +6, so use `abs(...)`. Storing the changes in a dict, name → change, makes the `max` easy. The number format is `:>+6.1f`.</details>

### Drill 3: Advanced: `practice/day05/seats.py`
**Goal:** find free seats next to each other. `X` is taken and `.` is free.
```python
rows = ["XX..X...", "X.X.X.X.", "........"]
requests = [3, 4, 9]
```
1. `find_seats(rows: list[str], count: int) -> tuple[int, int] | None` returns the first `(row, seat)`
   where `count` free seats start, both counted from 1. Otherwise it returns `None`.
2. Handle the requests in batches of 2, using a `while` loop with `:=`.

Print exactly:
```
Batch 1
  3 seats: row 1, seat 6
  4 seats: row 3, seat 1
Batch 2
  9 seats: not found
```

<details><summary>Hint 1</summary>A string has a method that finds a piece of text and tells you where it starts. What text are you looking for?</details>
<details><summary>Hint 2</summary>`find` returns `-1` when there's no match. Remember that `-1` is truthy.</details>
<details><summary>Hint 3</summary>For batches: a slice of an empty list is an empty list, which is falsy, so it can end the `while`. Move the start forward by 2 each round.</details>

### Expert stretch goals (optional)
1. Solve `find_seats` again without `find`, using nested loops and `for … else`.
2. Write FizzBuzz for 1–30 with a conditional expression and `or`, without any `if` statement.
3. Write `first_missing(nums)` that returns the smallest missing positive number, using a set.

---

## Self-check (tick honestly before saying "done")
- [ ] I can list the falsy values from memory.
- [ ] I use `enumerate` and `zip` **without looking at this page**.
- [ ] I can explain what the `else` on a `for` loop means.
- [ ] I can explain why you shouldn't remove from a list while looping over it.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)
