# Day 12: Iterators, Generators & `itertools`

**Time:** 3 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up and Level 1 |
| 2 | Level 2 and Drill 1 |
| 3 | Level 3, then Drill 2 if time allows |

**Today you will:**
- See what a `for` loop really does behind the scenes.
- Write functions that produce values one at a time, with `yield`.
- Join small steps into a pipeline that handles huge data.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–11, answer before opening)
1. What is the difference between `[n for n in x]` and `(n for n in x)`?
2. Why does `sum(gen)` give 0 the second time?
3. How do you read a big file without loading all of it?
4. What does `deque(items, maxlen=5)` keep?
5. What does `next(gen, None)` do when there is nothing left?

<details><summary>Answers</summary>

1. The first builds a full list now. The second makes values one at a time.
2. A generator can be used only once.
3. Loop over the open file: `for line in f:`.
4. The last 5 elements.
5. Returns `None` instead of raising an error.
</details>

---

## Level 1: Beginner: what a loop really does

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Iterable** | Something you can loop over, like a list. Think of a book. |
| **Iterator** | The thing that remembers where you are. Think of a bookmark. |
| **Generator** | An iterator you write as a function with `yield`. |
| **Lazy** | Does the work only when someone asks for the next value. |

### Step 1: Do a loop by hand
```python
colors = ["red", "blue"]
it = iter(colors)
```
| Type this | You should see |
|---|---|
| `next(it)` | `'red'` |
| `next(it)` | `'blue'` |

Type `next(it)` once more. ✅ You see `StopIteration`. That's the signal for "nothing left".

A `for` loop does exactly this: it calls `iter`, then `next` again and again, and stops at `StopIteration`.

### Step 2: The list isn't used up, the iterator is
| Type this | You should see |
|---|---|
| `list(it)` | `[]` |
| `list(iter(colors))` | `['red', 'blue']` |

Each call to `iter(colors)` gives a **new** bookmark. That's why you can loop over a list many times.

### Step 3: Write your first generator
```python
def count_to(limit):
    n = 1
    while n <= limit:
        yield n
        n += 1
```
| Type this | You should see |
|---|---|
| `list(count_to(3))` | `[1, 2, 3]` |
| `sum(count_to(4))` | `10` |

`yield` hands out one value and then **pauses**. The next request continues right after the `yield`.

### Step 4: Watch it pause
```python
def noisy():
    print("start")
    yield 1
    print("middle")
    yield 2
    print("end")
g = noisy()
```
✅ Nothing is printed yet! Calling a generator function only creates the generator.

Now type `next(g)`. ✅ You see `start`, then `1`.
Type `next(g)` again. ✅ You see `middle`, then `2`.

> 🧠 `return` ends a function. `yield` pauses it.

---

## Level 2: Intermediate: generators at work

### Transform and filter
```python
from collections.abc import Iterable, Iterator
def clean(lines: Iterable[str]) -> Iterator[str]:
    for line in lines:
        if line.strip():
            yield line.strip()
```
| Type this | You should see |
|---|---|
| `list(clean([" a ", "", "b\n"]))` | `['a', 'b']` |

It works on a list, an open file or another generator. The type hints say: "I accept anything you can loop over, and I
return an iterator".

### Endless generators
```python
def evens():
    n = 0
    while True:
        yield n
        n += 2
```
It's safe, because nobody computes a value until it's asked for. Just never call `list(evens())`!

### `itertools`: the toolbox
```python
from itertools import islice, chain, batched, count, takewhile, pairwise, groupby
```
| Type this | You should see | Job |
|---|---|---|
| `list(islice(evens(), 3))` | `[0, 2, 4]` | Take the first n |
| `list(chain([1], [2, 3]))` | `[1, 2, 3]` | One after another |
| `list(batched("abcde", 2))` | `[('a', 'b'), ('c', 'd'), ('e',)]` | Cut into groups |
| `list(pairwise([1, 2, 4]))` | `[(1, 2), (2, 4)]` | Neighbours |
| `list(takewhile(lambda n: n < 5, evens()))` | `[0, 2, 4]` | Until the test fails |

`islice` is slicing for iterators. `islice(it, 2, 5)` skips 2 and stops before position 5.

---

## Level 3: Advanced: pipelines

### Connect generators
Each step pulls from the step before it. Only **one** element travels through at a time:
```python
def numbers(lines):
    for line in lines:
        yield int(line)
raw = ["5", " ", "12", "7"]
big = (n for n in numbers(clean(raw)) if n > 6)
```
| Type this | You should see |
|---|---|
| `list(big)` | `[12, 7]` |

It would work the same way for a file with a billion lines.

### `yield from`: pass on everything
```python
def flatten(items):
    for item in items:
        if isinstance(item, list):
            yield from flatten(item)
        else:
            yield item
```
| Type this | You should see |
|---|---|
| `list(flatten([1, [2, [3, 4]], 5]))` | `[1, 2, 3, 4, 5]` |

`yield from x` means "for each value in x, yield it".

### A used-up generator fails silently
```python
gen = count_to(3)
```
| Type this | You should see |
|---|---|
| `max(gen)` | `3` |
| `list(gen)` | `[]` |

If you need the values twice, make a list, or call the function again.

### Errors come late
Because the body runs only on the first `next`, a check inside a generator doesn't run when you call it. If you want to reject bad
arguments immediately, check in a normal function that then returns the generator.

### Clean-up
`try`/`finally` and `with` work inside a generator. The clean-up runs when the generator finishes or is closed. If someone
stops halfway, it may run much later.

---

## Level 4: Expert: write the protocol yourself

An **iterable** has `__iter__`, which returns an iterator. An **iterator** has `__next__`, and an `__iter__` that returns itself.

The easiest way to build a reusable iterable is to make `__iter__` a generator:
```python
class Countdown:
    def __init__(self, start):
        self.start = start
    def __iter__(self):
        yield from range(self.start, 0, -1)
```
```python
c = Countdown(3)
```
| Type this | You should see |
|---|---|
| `list(c)` | `[3, 2, 1]` |
| `list(c)` | `[3, 2, 1]` |

It works twice, because each loop calls `__iter__` and gets a new generator. (Classes come on Day 17.)

More notes:
- **Generators can also receive values** with `gen.send(x)`. You'll rarely need it.
- **`groupby` groups only neighbours.** Sort by the same key first (Day 54).
- **`itertools.tee`** splits one iterator into two, but stores what only one side has read. A list is often simpler.
- **A generator is slightly slower per element than a list.** Its strengths are memory and starting immediately.
- **`Iterator[int]`** is the usual return type of a generator function.

---

## Pitfalls
- **Calling a generator function and expecting it to run.** Nothing happens until you loop over it.
- **`len(gen)` and `gen[0]`** don't work. Use `sum(1 for _ in gen)` or `next(gen)`.
- **Looping twice** over the same generator, `zip`, `map` or open file: the second loop gets nothing.
- **Returning a generator from inside `with open(...)`:** the file is closed before anyone reads it. Put the `with` inside the generator.
- **`x in gen`** uses up everything until it finds `x`.
- **`raise StopIteration` inside a generator** becomes a `RuntimeError`. Use `return` to finish.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| By hand | `it = iter(items)` `next(it)` `next(it, default)` |
| Generator | `def f(): ... yield value` |
| Pass on | `yield from other` |
| Take n | `islice(it, n)` |
| Join | `chain(a, b)` `chain.from_iterable(lists)` |
| Cut up | `batched(items, n)` `pairwise(items)` |
| Stop early | `takewhile(test, it)` |
| Type hint | `-> Iterator[str]`, from `collections.abc` |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. Is a list an iterator? Try `next([1, 2])` and read the error.
2. What does `iter(it) is it` give, when `it` is an iterator?
3. What do `list(zip(count(1), "ab"))` and `list(enumerate("ab", 1))` have in common?
4. What does `list(islice("abcdef", 1, None, 2))` give?
5. What happens with `list(batched("abc", 2, strict=True))`?

<details><summary>Answers</summary>

1. No: `TypeError: 'list' object is not an iterator`. It's an iterable.
2. `True`. An iterator returns itself.
3. Both give `[(1, 'a'), (2, 'b')]`. `count(1)` is an endless counter.
4. `['b', 'd', 'f']`
5. `ValueError`, because the last batch is incomplete.
</details>

---

## Drills (write every line yourself, no copy-paste)

Create the folder `practice/day12/`. You may type the sample **data** as shown. All the logic is yours.

### Drill 1: Beginner: `practice/day12/log_stream.py`
**Goal:** stream error messages out of log lines, and prove that it's lazy.
```python
LINES = ["INFO start\n", "ERROR disk full\n", "\n", "ERROR timeout\n", "INFO stop\n"]
```
1. `read_lines(lines)` yields each line, and prints `reading line N` just **before** it yields.
2. `errors_only(lines)` yields only the message of ERROR lines, without the word ERROR.

Take the first error with `next`, print it, then collect the rest in a list. Print exactly:
```
reading line 1
reading line 2
first: disk full
reading line 3
reading line 4
reading line 5
rest: ['timeout']
```

<details><summary>Hint 1</summary>`errors_only` takes any iterable of lines, so you can pass it the result of `read_lines`.</details>
<details><summary>Hint 2</summary>`enumerate` with `start=1` gives the line number.</details>
<details><summary>Hint 3</summary>If all five "reading" lines come first, a list is being built somewhere. Every step must use `yield`.</details>

### Drill 2: Intermediate: `practice/day12/big_log.py`
**Goal:** process a million log lines in almost no memory.
1. `fake_log(n)` yields `n` lines of text: `"ERROR 0"`, `"INFO 1"`, `"INFO 2"`… Line `i` is an ERROR if `i` can be divided by 10.
   The number after the level is `i % 100`.
2. `parse(lines)` yields `(level, number)` tuples, with the number as an `int`.
3. `only(level, records)` yields the numbers of that level.

Use a log of 1,000,000 lines and print exactly:
```
First 3 errors: [0, 10, 20]
Errors: 100000
Sum of errors: 4500000
First batch of 4: (0, 10, 20, 30)
```
**Requirements:** never build a list of all lines. Each output line starts a new pipeline.

<details><summary>Hint 1</summary>The pipeline is `only("ERROR", parse(fake_log(n)))`. A small function that builds it saves repeating.</details>
<details><summary>Hint 2</summary>To count without a list, sum a 1 for every element.</details>
<details><summary>Hint 3</summary>`islice` gives you the first 3, `batched` gives groups, and `next` takes the first group.</details>

### Drill 3: Advanced: `practice/day12/pages.py`
**Goal:** hide paging from the user. Many web services return results page by page.
```python
PAGES = [["a", "b"], ["c"], ["d", "e"]]
```
1. `fetch_page(number: int) -> list[str]` prints `fetching page N` (from 1) and returns that page, or `[]` after the last one.
2. A class `Items` whose objects can be looped over **more than once**. It yields single elements and fetches a page only when needed.

Take the first 3 elements with `islice`, then loop over everything. Print exactly:
```
fetching page 1
fetching page 2
first 3: ['a', 'b', 'c']
fetching page 1
fetching page 2
fetching page 3
fetching page 4
all: ['a', 'b', 'c', 'd', 'e']
```

<details><summary>Hint 1</summary>Look at `Countdown` in Level 4. Your `__iter__` can be a generator too.</details>
<details><summary>Hint 2</summary>`count(1)` gives the page numbers. An empty page means it's time to `return`.</details>
<details><summary>Hint 3</summary>`yield from` passes on all elements of one page.</details>

### Expert stretch goals (optional)
1. Write `window(items, n)` that yields overlapping groups of n, using a `deque` (Day 11).
2. Write `Countdown` again with `__next__` and no `yield`. Why does it work only once now?
3. Merge several sorted log files into one sorted stream with `heapq.merge`.

---

## Self-check (tick honestly before saying "done")
- [ ] I can explain iterable vs iterator with the book and bookmark picture.
- [ ] I can write a generator function **without looking at this page**.
- [ ] I can explain why nothing happens when I call one.
- [ ] I can connect two generators into a pipeline.
- [ ] I know what `islice`, `chain` and `batched` do.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)
