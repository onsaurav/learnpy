# Day 06: Comprehensions & Generator Expressions

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1, and dict and set comprehensions in Level 2 |
| 2 | Rest of Level 2, Drill 1, Level 3, then Drill 2 if time allows |

**Today you will:**
- Build a new list from an old one in a single readable line.
- Do the same for dicts and sets.
- Learn how to process data without storing all of it.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–05, answer before opening)
1. How do you loop with a position that starts at 1?
2. Name four falsy values.
3. What does `zip(a, b, strict=True)` do that `zip(a, b)` doesn't?
4. Why is `[[0] * 3] * 3` dangerous?
5. How do you group values under a key without `defaultdict`?

<details><summary>Answers</summary>

1. `for i, x in enumerate(items, start=1):`
2. For example `0`, `""`, `[]`, `None`.
3. Raises `ValueError` if the lengths differ.
4. All three rows are the same list.
5. `d.setdefault(key, []).append(value)`
</details>

---

## Level 1: Beginner: your first comprehension

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Comprehension** | A short way to build a collection from a loop. |
| **Filter** | Keep only the elements that pass a test. |
| **Generator expression** | Looks like a comprehension, but makes one value at a time instead of a full list. |

### Step 1: Start with the loop you know
```python
nums = [1, 2, 3, 4]
squares = []
for n in nums:
    squares.append(n * n)
```
✅ `squares` is `[1, 4, 9, 16]`.

### Step 2: Write the same thing in one line
| Type this | You should see |
|---|---|
| `[n * n for n in nums]` | `[1, 4, 9, 16]` |

Read it in this order: "for each `n` in `nums`, give me `n * n`".
```
[ n * n      for n in nums ]
  what I     where it
  want       comes from
```

### Step 3: Add a filter
| Type this | You should see |
|---|---|
| `[n for n in nums if n > 2]` | `[3, 4]` |
| `[n * n for n in nums if n % 2 == 0]` | `[4, 16]` |

The `if` at the end decides **which** elements are kept.

### Step 4: Use it on real text
| Type this | You should see |
|---|---|
| `[w.upper() for w in ["a", "b"]]` | `['A', 'B']` |
| `[int(p) for p in "3,5,8".split(",")]` | `[3, 5, 8]` |
| `[w.strip() for w in " a ; b ".split(";")]` | `['a', 'b']` |

### Step 5: Understand the line from Day 01
You already used this as a tool:
```python
public = [name for name in dir(str) if not name.startswith("_")]
```
Now you can read it: "each name in `dir(str)`, if it doesn't start with an underscore".

---

## Level 2: Intermediate: more shapes

### `if` at the front vs `if` at the end
| Type this | You should see | Job |
|---|---|---|
| `[n for n in nums if n > 2]` | `[3, 4]` | Filter: drops elements |
| `[n if n > 2 else 0 for n in nums]` | `[0, 0, 3, 4]` | Choose: keeps every element |

The front version is the conditional expression from Day 05, and it always needs an `else`.

### Dict and set comprehensions
| Type this | You should see |
|---|---|
| `{w: len(w) for w in ["fig", "pear"]}` | `{'fig': 3, 'pear': 4}` |
| `{v: k for k, v in {"a": 1}.items()}` | `{1: 'a'}` |
| `{n % 3 for n in [3, 4, 6]}` | `{0, 1}` |

### Feeding other functions
When a function takes an iterable, leave out the square brackets. This is a **generator expression**:

| Type this | You should see |
|---|---|
| `sum(n * n for n in nums)` | `30` |
| `max(len(w) for w in ["fig", "pear"])` | `4` |
| `any(n > 3 for n in nums)` | `True` |
| `sum(n > 2 for n in nums)` | `2` |
| `", ".join(str(n) for n in nums)` | `'1, 2, 3, 4'` |

The fourth row counts matches. It works because `True` counts as 1 and `False` as 0.

### Find the first match with `next`
| Type this | You should see |
|---|---|
| `next(n for n in nums if n > 2)` | `3` |
| `next((n for n in nums if n > 9), None)` | `None` |

The second argument is the default. Without it, no match raises `StopIteration`.
With a default you need brackets around the generator expression.

---

## Level 3: Advanced: nesting and laziness

### Two `for`s
The order is the same as in nested loops, read left to right:
```python
grid = [[1, 2], [3, 4]]
flat = [cell for row in grid for cell in row]
```
✅ `flat` is `[1, 2, 3, 4]`. The loop equivalent is `for row in grid:` with `for cell in row:` inside it.

### A comprehension inside a comprehension
This keeps the 2-level shape:

| Type this | You should see |
|---|---|
| `[[c * 10 for c in row] for row in grid]` | `[[10, 20], [30, 40]]` |
| `[[0] * 2 for _ in range(2)]` | `[[0, 0], [0, 0]]` |

The second row is the safe way to build a grid (Day 03). Each round makes a **new** row.

### Lists are eager, generators are lazy
- `[...]` computes everything now and keeps it all in memory.
- `(...)` computes one value each time someone asks.
```python
import sys
big_list = [n for n in range(100_000)]
big_gen = (n for n in range(100_000))
```
| Type this | You should see |
|---|---|
| `sys.getsizeof(big_list) > 500_000` | `True` |
| `sys.getsizeof(big_gen) < 1_000` | `True` |

### A generator can be used only once
```python
gen = (n for n in [1, 2, 3])
```
| Type this | You should see |
|---|---|
| `sum(gen)` | `6` |
| `sum(gen)` | `0` |

The second time it's already empty, and you get no error. If you need the values twice, build a list.

### Names stay inside
The loop name in a comprehension doesn't leak out. After `[n for n in nums]`, an outer `n` keeps its old value.

---

## Level 4: Expert: when to use a plain loop

A comprehension says "I'm building a collection". Use a loop instead when:
- You need `try`, `break`, or several steps per element.
- The line has two `for`s **and** an `if`, or doesn't fit on one line comfortably.
- You only want side effects. Never write `[print(x) for x in items]`. It builds a list of `None`.

More notes:
- **`sum(x for x in items)`** needs almost no memory. **`sum([x for x in items])`** builds a list first.
- **`"".join(...)` is an exception.** It needs a list inside anyway, so both forms perform about the same.
- **`any` with a generator stops at the first match.** With a list, everything is computed first.
- **The walrus avoids double work:** `[y for x in items if (y := clean(x))]`.
- **`map` and `filter` exist**, but comprehensions are the usual style. `map(int, parts)` is still common for a ready-made function.

---

## Pitfalls
- **`{n for n in nums}` is a set. `{n: n for n in nums}` is a dict.** The colon decides.
- **`(n for n in nums)` is not a tuple.** Use `tuple(n for n in nums)`.
- **`[n for n in nums if n > 2 else 0]`** is a syntax error. With `else`, the condition goes to the front.
- **Nested `for`s in the wrong order** raise `NameError`. The outer loop comes first.
- **Reusing a finished generator** gives nothing, without an error.
- **Repeated keys in a dict comprehension:** the last one wins, silently.

---

## Cheat sheet (review this tomorrow morning)
| Shape | Form |
|---|---|
| List | `[f(x) for x in items if test(x)]` |
| Choose | `[a if test(x) else b for x in items]` |
| Dict | `{k: v for k, v in pairs}` |
| Set | `{f(x) for x in items}` |
| Lazy | `sum(f(x) for x in items)` |
| Count matches | `sum(test(x) for x in items)` |
| First match | `next((x for x in items if test(x)), None)` |
| Flatten | `[cell for row in grid for cell in row]` |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. What does the REPL show when you type `(n for n in [1, 2])`?
2. What does `[a + b for a in "ab" for b in "12"]` give?
3. Turn `{"a": 1, "b": 2}` into `{"A": 1, "B": 2}` in one line.
4. What does `list(zip(*[[1, 2], [3, 4]]))` give? What did the star do?
5. What does `len(n for n in [1, 2])` do?

<details><summary>Answers</summary>

1. Something like `<generator object <genexpr> at 0x...>`. No values were computed yet.
2. `['a1', 'a2', 'b1', 'b2']`
3. `{k.upper(): v for k, v in d.items()}`
4. `[(1, 3), (2, 4)]`. The star passed each row as its own argument, so rows and columns swapped.
5. `TypeError`. A generator doesn't know its length.
</details>

---

## Drills (write every line yourself, no copy-paste)

Create the folder `practice/day06/`. You may type the sample **data** as shown. All the logic is yours.

### Drill 1: Beginner: `practice/day06/sales_summary.py`
**Goal:** summarise sales with comprehensions.
```python
sales = [("north", "pen", 120.0), ("south", "pad", 80.5), ("north", "ink", 45.0),
         ("east", "pen", 200.0), ("south", "pen", 19.5)]
```
Print exactly:
```
Regions: east, north, south
Pen sales: [120.0, 200.0, 19.5]
Totals: {'east': 200.0, 'north': 165.0, 'south': 100.0}
Sales of 100 or more: 2
```
**Requirements:** one comprehension or generator expression per line of output. No `append`.

<details><summary>Hint 1</summary>Unpack in the comprehension: `for region, product, amount in sales`. Use `_` for parts you don't need.</details>
<details><summary>Hint 2</summary>A set comprehension gives you the regions without repeats. Then sort them.</details>
<details><summary>Hint 3</summary>For the totals: a dict comprehension over the sorted regions, whose value is a `sum(...)` that loops over `sales` and keeps only that region.</details>

### Drill 2: Intermediate: `practice/day06/table_tools.py`
**Goal:** work with rows and columns.
```python
table = [[1, 2, 3], [4, 5, 6]]
```
Print exactly:
```
Flat: [1, 2, 3, 4, 5, 6]
Transposed: [[1, 4], [2, 5], [3, 6]]
Row totals: [6, 15]
Column totals: [5, 7, 9]
Even cells: [(0, 1), (1, 0), (1, 2)]
```
**Requirements:** write one function per line, with type hints. "Transposed" swaps rows and columns.
"Even cells" are the `(row, column)` positions of even numbers.

<details><summary>Hint 1</summary>REPL exploration 4 already shows how to swap rows and columns.</details>
<details><summary>Hint 2</summary>`zip` gives tuples, but the output shows lists. Convert each one.</details>
<details><summary>Hint 3</summary>For the positions, use two `for`s, each with `enumerate`. Column totals can reuse your transpose function.</details>

### Drill 3: Advanced: `practice/day06/word_index.py`
**Goal:** build a search index: which files contain each word?
```python
docs = {"a.txt": "red blue red", "b.txt": "blue green"}
```
Print exactly:
```
blue   a.txt, b.txt
green  b.txt
red    a.txt
Longest word: green
First word over 4 letters: green
First word over 9 letters: none
Generator is smaller: True
```
**Requirements:**
1. The index is one dict comprehension, `word → sorted list of files`. A file appears once per word.
2. Use `next` with a default for the "first word" lines, searching the sorted words.
3. The last line compares the memory of a list and a generator over 100,000 numbers.

<details><summary>Hint 1</summary>First build the set of all words from all files, with two `for`s.</details>
<details><summary>Hint 2</summary>Then, for each word in sorted order, make a list of the files whose text contains it.</details>
<details><summary>Hint 3</summary>Compare against `text.split()`, not `text`. Otherwise `"red"` would also match inside `"hundred"`.</details>

### Expert stretch goals (optional)
1. Your index searches every file again for every word. Rewrite it with one pass and `setdefault`. Which is clearer?
2. Write a comprehension for all prime numbers below 100.
3. Time `sum([...])` against `sum(...)` for 1,000,000 numbers. Is the generator faster, or only smaller?

---

## Self-check (tick honestly before saying "done")
- [ ] I can turn a loop with `append` into a comprehension **without looking at this page**.
- [ ] I know where `if` goes when filtering, and where it goes with `else`.
- [ ] I can write a dict comprehension from memory.
- [ ] I can explain why a generator works only once.
- [ ] I can name a case where a plain loop is better.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Review 1](review-1-days-01-06.md) before Day 07.
