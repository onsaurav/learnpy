# Day 03: Lists, Tuples & Unpacking

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1, and `sort` vs `sorted` in Level 2 |
| 2 | Rest of Level 2, Drill 1, Level 3, then Drill 2 if time allows |

**Today you will:**
- Store many values in a list, and change that list.
- Learn when a tuple is the better choice.
- Understand why changing one list can change "another" one.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–02, answer before opening)
1. What does `"python"[1:3]` give?
2. How do you turn `"a,b,c"` into a list? And back into text joined with dashes?
3. Why does `name.upper()` alone not change `name`?
4. Write an f-string that shows `price` with 2 decimals, right-aligned in 10 characters.
5. Which command opens the REPL?

<details><summary>Answers</summary>

1. `'yt'`. The start is included, the stop is not.
2. `"a,b,c".split(",")`, then `"-".join(items)`.
3. Strings are immutable. The method returns a new string, which you must give a name.
4. `f"{price:>10.2f}"`
5. `uv run python`
</details>

---

## Level 1: Beginner: what lists and tuples are

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **List** | An ordered collection you can change. Written `[1, 2, 3]`. |
| **Tuple** | An ordered collection you can't change. Written `(1, 2, 3)`. |
| **Element** | One item inside a list or tuple. |
| **Mutable** | Can be changed after it's created. Lists are mutable. |
| **Unpacking** | Giving each element its own name in one line: `a, b = pair`. |

### Step 1: Make a list and read from it
Open the REPL and type:
```python
nums = [30, 10, 20]
```
Indexes and slices work exactly like they do for strings (Day 02):

| Type this | You should see |
|---|---|
| `nums[0]` | `30` |
| `nums[-1]` | `20` |
| `nums[1:]` | `[10, 20]` |
| `len(nums)` | `3` |
| `10 in nums` | `True` |

### Step 2: Change the list
Unlike a string, a list can be changed in place. Type each line:
```python
nums.append(40)
nums[0] = 99
nums.insert(1, 5)
```
✅ Now type `nums`. You see `[99, 5, 10, 20, 40]`.
`append` adds at the end. `insert(1, 5)` puts `5` at index 1 and moves the rest along.

### Step 3: Remove things
| Code | What it does |
|---|---|
| `nums.pop()` | Removes the last element **and gives it back** |
| `nums.pop(0)` | Removes the element at index 0 and gives it back |
| `nums.remove(10)` | Removes the first `10` it finds. `ValueError` if there is none |
| `nums.clear()` | Empties the list |

Try `nums.pop()`. ✅ You see `40`, and `nums` is one shorter.

### Step 4: Make a tuple
```python
point = (3, 4)
```
Type `point[0]`. ✅ You see `3`. Now try `point[0] = 9`. ✅ You see:
```
TypeError: 'tuple' object does not support item assignment
```
> 🧠 The **comma** makes the tuple, not the brackets. `(5)` is just the number 5. `(5,)` is a tuple.

### Step 5: Unpack
```python
x, y = point
```
✅ `x` is `3` and `y` is `4`. The number of names must match the number of elements.
`a, b, c = point` gives `ValueError: not enough values to unpack (expected 3, got 2)`.

Swapping two names uses the same idea: `x, y = y, x`.

### Which one should I use?
- **List:** many things of the same kind, and the number may change. Example: file names.
- **Tuple:** a fixed group where each position has a meaning. Example: `(name, score)`.

---

## Level 2: Intermediate: sorting and unpacking

### `sort` vs `sorted`
| | `items.sort()` | `sorted(items)` |
|---|---|---|
| Changes the original? | Yes | No |
| Gives back | `None` | A new list |
| Works on | Lists only | Anything you can loop over |

| Type this | You should see |
|---|---|
| `sorted([3, 1, 2])` | `[1, 2, 3]` |
| `sorted([3, 1, 2], reverse=True)` | `[3, 2, 1]` |
| `sorted("cab")` | `['a', 'b', 'c']` |
| `print([3, 1].sort())` | `None` |

### Sorting by something else: `key=`
`key=` takes a **function**. Python calls it on every element and sorts by the results.
```python
words = ["pear", "Fig", "banana"]
```
| Type this | You should see |
|---|---|
| `sorted(words)` | `['Fig', 'banana', 'pear']` |
| `sorted(words, key=str.lower)` | `['banana', 'Fig', 'pear']` |
| `sorted(words, key=len)` | `['Fig', 'pear', 'banana']` |

Write `key=len`, not `key=len()`. You hand over the function itself. Python does the calling.

For your own rule, use a **lambda**: a tiny function with no name (more on Day 07).
```python
pairs = [("a", 3), ("b", 1), ("c", 3)]
by_number = sorted(pairs, key=lambda pair: pair[1])
```
✅ `by_number` is `[('b', 1), ('a', 3), ('c', 3)]`. Equal elements keep their original order.
That promise is called a **stable** sort.

**Two rules at once:** return a tuple from the key. Tuples compare left to right.
`key=lambda p: (-p[1], p[0])` means "highest number first, then by name".

### Starred unpacking
A `*` collects whatever is left into a **list**:
```python
first, *rest = [1, 2, 3, 4]
head, *middle, last = [1, 2, 3, 4]
```
| Type this | You should see |
|---|---|
| `rest` | `[2, 3, 4]` |
| `middle` | `[2, 3]` |

The star also spreads a list out inside a new one:

| Type this | You should see |
|---|---|
| `[0, *rest, 5]` | `[0, 2, 3, 4, 5]` |

### More everyday tools
| Type this | You should see |
|---|---|
| `[1, 2] + [3]` | `[1, 2, 3]` |
| `[0] * 3` | `[0, 0, 0]` |
| `[5, 6, 5].count(5)` | `2` |
| `[5, 6, 5].index(6)` | `1` |
| `list("abc")` | `['a', 'b', 'c']` |
| `sum([1, 2, 3])` | `6` |

- `extend` adds every element of another collection. `append` adds one thing, even if it's a list.
- `list(reversed(items))` gives a new reversed list. `items.reverse()` changes the original.

---

## Level 3: Advanced: names, copies and identity

### A name is a label, not a box
```python
a = [1, 2]
b = a
b.append(3)
```
✅ Type `a`. You see `[1, 2, 3]`! There is only **one** list, with two names. This is called **aliasing**.

### `==` vs `is`
```python
c = [1, 2, 3]
```
| Type this | You should see | Question it answers |
|---|---|---|
| `a == c` | `True` | Do they hold equal values? |
| `a is c` | `False` | Are they the very same object? |
| `a is b` | `True` | Same object, two names |

Use `==` for values. Use `is` only for `None`: `if x is None`.

### Making a copy
```python
grid = [[1, 2], [3, 4]]
shallow = grid.copy()
shallow[0].append(99)
```
✅ Type `grid`. You see `[[1, 2, 99], [3, 4]]`. The outer list was copied, but the inner lists are shared.

| Kind | How | What is copied |
|---|---|---|
| **Shallow** | `items.copy()`, `items[:]`, `list(items)` | Only the outer list |
| **Deep** | `copy.deepcopy(items)` (after `import copy`) | Everything, all the way down |

A shallow copy is enough when the elements are numbers, strings or other immutable things.

### Tuples can hold mutable things
A tuple can't swap its elements, but a list **inside** it can still change:
```python
t = (1, [2])
t[1].append(3)
```
✅ `t` is `(1, [2, 3])`.

---

## Level 4: Expert: professional notes
- **Speed.** A list is a row of slots in memory. `items[i]`, `append` and `pop()` are fast at any size.
  `insert(0, x)`, `pop(0)` and `x in items` get slower as the list grows. For fast work at
  both ends, use `deque` (Day 11). For fast `in` checks, use a `set` (Day 04).
- **Lists grow in jumps.** Python reserves spare slots, so most `append` calls don't need to move anything.
- **Sorting is Timsort.** It's very quick on data that's already partly sorted.
- **`operator.itemgetter(1)`** is a ready-made version of `lambda pair: pair[1]`.
- **Type hints:** `list[int]` is a list of any length. `tuple[str, int]` is exactly 2 elements.
  `tuple[int, ...]` is any number of ints.
- **Return tuples for small results**, but once there are 3 or more fields, prefer names (dataclasses, Day 18).

---

## Pitfalls
- **`items = items.sort()`** makes `items` become `None`. Use `items.sort()` or `items = sorted(items)`.
- **`[[0] * 3] * 3`** makes three names for the **same** row. Changing one changes all three.
  Use `[[0] * 3 for _ in range(3)]`.
- **Removing while looping** skips elements. Build a new list instead (Day 06).
- **`append([1, 2])`** adds one list as a single element. Use `extend([1, 2])` for two elements.
- **`x = 5,`** creates a tuple by accident. Look for the stray comma.
- **Mixed types don't sort.** `sorted([1, "a"])` raises `TypeError`.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Add | `append(x)` `extend(items)` `insert(i, x)` |
| Remove | `pop()` `pop(i)` `remove(x)` `clear()` |
| Sort | `sorted(items, key=f, reverse=True)` → new, `items.sort()` → `None` |
| Unpack | `a, b = pair` `first, *rest = items` `[*a, *b]` |
| Copy | `items.copy()` shallow, `copy.deepcopy(items)` deep |
| Compare | `==` same value, `is` same object |
| Tuple | `(1, 2)`, one element: `(1,)` |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. How many public methods does a tuple have? Why so few?
2. What does `[1, 2, 3] < [1, 3]` give? Why?
3. What does `nums[1:2] = [7, 8, 9]` do to `nums = [1, 2, 3]`?
4. What do `[1, 2, 3][5]` and `[1, 2, 3][5:]` give?
5. What does `min("banana", "fig", key=len)` give?

<details><summary>Answers</summary>

1. Two: `count` and `index`. All the others would have to change it.
2. `True`. Lists compare element by element. `2 < 3` decides it.
3. `nums` becomes `[1, 7, 8, 9, 3]`. A slice can be replaced by any number of elements.
4. `IndexError`, and `[]`. Slices are forgiving (Day 02).
5. `'fig'`
</details>

---

## Drills (write every line yourself, no copy-paste)

Create the folder `practice/day03/`. You may type the sample **data** as shown. All the logic is yours.

### Drill 1: Beginner: `practice/day03/leaderboard.py`
**Goal:** rank players by score.
```python
scores = [("Ada", 91), ("Linus", 78), ("Grace", 97), ("Guido", 91), ("Tim", 64)]
```
Print exactly:
```
1. Grace   97
2. Ada     91
3. Guido   91
4. Linus   78
5. Tim     64
Best: Grace, worst: Tim
Original first player: Ada
```
**Requirements:** don't change `scores`. Unpack each pair into two names. Get best and worst from the sorted list.

<details><summary>Hint 1</summary>One of the two sorting tools leaves the original alone.</details>
<details><summary>Hint 2</summary>The score is at index 1 of each pair, so you need a `key=`. Highest first needs one more argument.</details>
<details><summary>Hint 3</summary>Loop with `for name, score in ranked:` and keep a counter that starts at 1. Align with `:<7` for the name and `:>3` for the score.</details>

### Drill 2: Intermediate: `practice/day03/playlist.py`
**Goal:** three functions that return a **new** list and never change their input.
1. `unique(items: list[str]) -> list[str]` removes repeats and keeps the first of each, in order.
2. `move(items: list[str], old: int, new: int) -> list[str]` moves one element to another index.
3. `rotate(items: list[str], steps: int) -> list[str]` moves the first `steps` elements to the end.
   It must work for negative steps, steps larger than the list, and an empty list.

```python
songs = ["Intro", "Sunrise", "Echo", "Sunrise", "Finale", "Echo"]
```
Print exactly:
```
unique:     ['Intro', 'Sunrise', 'Echo', 'Finale']
move 3->0:  ['Finale', 'Intro', 'Sunrise', 'Echo']
rotate 1:   ['Sunrise', 'Echo', 'Finale', 'Intro']
rotate -1:  ['Finale', 'Intro', 'Sunrise', 'Echo']
rotate 5:   ['Sunrise', 'Echo', 'Finale', 'Intro']
empty:      []
songs unchanged: True
```
`move` and `rotate` use the result of `unique`.

<details><summary>Hint 1</summary>For `move`: copy first, then take the element out and put it back. Two methods from Level 1 do this.</details>
<details><summary>Hint 2</summary>For `rotate`: the answer is two slices joined with `+`.</details>
<details><summary>Hint 3</summary>The remainder operator `%` brings any step count into range, even a negative one. It fails for a length of 0, so handle the empty list first.</details>

### Drill 3: Advanced: `practice/day03/board.py`
**Goal:** a 3×3 game board with undo.
1. The board is a list of 3 lists. Every cell starts as `"."`.
2. `place(board, history, row, col, mark)` saves a snapshot of the board in `history`, then sets the cell.
3. `undo(history)` returns the last snapshot and removes it from `history`.

Play X at (0, 0), O at (1, 1) and X at (2, 2). Then undo once. Print exactly:
```
X . .
. O .
. . X
After undo:
X . .
. O .
. . .
Snapshots left: 2
```

<details><summary>Hint 1</summary>If all three rows change together, read the second pitfall again.</details>
<details><summary>Hint 2</summary>If undo gives back the board you already have, your snapshot is only another name, or a copy that shares its rows.</details>
<details><summary>Hint 3</summary>The board is a list of lists, so a shallow copy isn't enough. The last snapshot is at the end, where one method both removes and returns it.</details>

### Expert stretch goals (optional)
1. Sort `scores` by highest score, and by name **backwards** for ties. Think about why `-name` can't work.
2. Write `chunk(items, size)` that cuts a list into pieces of `size`, using only slices.
3. Use the `timeit` module to compare `items.insert(0, x)` with `items.append(x)` on 100,000 elements.

---

## Self-check (tick honestly before saying "done")
- [ ] I can say when I'd use a tuple instead of a list.
- [ ] I know what `items.sort()` returns.
- [ ] I can sort by a key **without looking at this page**.
- [ ] I can explain why `b = a` doesn't copy a list.
- [ ] I can explain shallow vs deep copy.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)
