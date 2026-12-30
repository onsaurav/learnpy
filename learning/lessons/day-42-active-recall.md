# Day 42: Active Recall and Refactor Session

**Time:** 2–3 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, the rules, Kata 1 and Kata 2 |
| 2 | Kata 3 |
| 3 | The refactor: an old script brought up to today's level |

**Today you will:**
- Write three small programs with **no** Google, no AI, no lesson pages. Only the REPL, `help()` and `dir()`.
- Find out what you really remember, and what needs another pass.
- Rewrite one of your early scripts with everything you've learned since.

> Today has **no new theory**. This day is about pulling things out of memory, which is what builds fluency.

---

## Warm-up (10 min, from all earlier days, answer on paper)
1. Write (on paper) a dict comprehension that maps each word in a list to its length.
2. What is the difference between `sorted(xs)` and `xs.sort()`?
3. Write the signature of a function that takes any number of keyword arguments.
4. Name the three methods a context manager class needs... or is it two?
5. What does `@dataclass(frozen=True, slots=True)` give you?
6. When does `asyncio.TaskGroup` cancel the other tasks?
7. What does `Path(__file__).parent` return?

<details><summary>Answers</summary>

1. `{word: len(word) for word in words}`
2. `sorted` returns a **new** list and works on any iterable. `.sort()` changes the list in place and returns `None`.
3. `def f(**kwargs: str) -> None:` (`kwargs` is a dict).
4. Two: `__enter__` and `__exit__`.
5. Immutable instances (assigning raises `FrozenInstanceError`), hashable, and no `__dict__` (less memory).
6. As soon as one task raises an exception (other than `CancelledError`).
7. The folder containing the current file.
</details>

---

## The rules (read them twice)
1. **No search engine, no AI, no lesson files, no old code** while writing the katas.
2. Allowed: the REPL, `help(x)`, `dir(x)`, `python -m pydoc <name>`, tracebacks, and your **own** cheat-sheet notes on paper.
3. Set a timer for each kata. Stop when it rings, even if unfinished.
4. When you're done (or the time is up), write down in `practice/day42/REFACTOR.md`:
   - what you had to look up with `help()`,
   - what you couldn't remember at all,
   - how long each kata took.
5. Only **then** may you look at lessons to fill gaps. Add the gaps to Weak Spots in PROGRESS.md (your tutor will do it if you say "done").

> 🧠 Struggling to remember is not failure. The effort of recalling is exactly what makes memory stick.

---

## Kata 1 (beginner, 20 min): word statistics
**File:** `practice/day42/kata1.py`

Read a text file whose path is given on the command line (`sys.argv[1]`) and print:
```
Lines:       42
Words:       318
Unique:      176
Top 5:
  the       21
  python    12
  and       11
  a          9
  to         8
Longest:     comprehension (13)
```
**Requirements:** `pathlib`, `collections.Counter`, words are lowercase with punctuation removed, a `main()` function,
`if __name__ == "__main__":`, type hints everywhere, aligned output with f-string format specs. A missing file prints a friendly error and exits with code 1.

<details><summary>Hint 1</summary>Which `Counter` method gives the top N? Try `dir(Counter)`.</details>
<details><summary>Hint 2</summary>`help(str.strip)`: it accepts a set of characters to remove. `string.punctuation` exists.</details>
<details><summary>Hint 3</summary>`max(..., key=...)` for the longest word. `sys.exit(1)` for the error exit.</details>

---

## Kata 2 (intermediate, 30 min): an expense ledger
**File:** `practice/day42/kata2.py`

A small in-memory ledger:
- An `Expense` dataclass: `date` (a `date`), `category` (a `StrEnum`: food, transport, rent, fun), `amount` (`Decimal`), `note` (optional).
- A `Ledger` class: `add(expense)`, `total() -> Decimal`, `by_category() -> dict[Category, Decimal]`,
  `in_month(year, month) -> list[Expense]`, `__len__`, `__iter__`.
- Load expenses from a CSV file with the `csv` module (columns: `date,category,amount,note`), and skip bad rows with a logged warning.
- Print a report sorted by amount, biggest category first.

```
2026-12 report (7 expenses)
rent        900.00
food        143.25
transport    61.80
fun          40.00
TOTAL      1145.05
```

<details><summary>Hint 1</summary>`date.fromisoformat`, `Decimal(text)`, `Category(text)`: each can raise. Which exceptions? Try them in the REPL with bad input.</details>
<details><summary>Hint 2</summary>`defaultdict(Decimal)` makes summing per category short.</details>
<details><summary>Hint 3</summary>`csv.DictReader` gives each row as a dict with the header names as keys.</details>

---

## Kata 3 (advanced, 45 min): concurrent link checker
**File:** `practice/day42/kata3.py`

A Typer command: `uv run python practice/day42/kata3.py urls.txt --concurrency 5 --timeout 3`
- Read URLs (one per line, ignore blank lines and lines starting with `#`).
- Check them **concurrently** with `httpx.AsyncClient`, `asyncio.TaskGroup` and a `Semaphore`.
- Result per URL: a frozen dataclass with `url`, `status: int | None`, `ms: float`, `error: str | None`.
- Print a Rich table sorted by time, with OK rows green and failures red, then a summary line.
- Exit code 0 if all are OK, 1 if any failed.

<details><summary>Hint 1</summary>`help(asyncio.Semaphore)`: it's used with `async with`.</details>
<details><summary>Hint 2</summary>Catch `httpx.HTTPError` inside each task, so one bad URL doesn't cancel the whole group.</details>
<details><summary>Hint 3</summary>`time.perf_counter()` for timing. `raise typer.Exit(code=1)` for the exit code.</details>

---

## The refactor (sitting 3)
Pick your **oldest** script with some real logic (Day 02–08 are good candidates, or `basic.py` from Day 01).
Without changing what it does, bring it up to today's standard. Write the before/after notes in `REFACTOR.md`.

Checklist:
- [ ] `main()` + `if __name__ == "__main__":`
- [ ] Type hints on every function, built-in generics (`list[str]`, `X | None`)
- [ ] `pathlib` instead of string paths, `with` for files
- [ ] Comprehensions where they're clearer than loops (and loops where they're clearer than comprehensions)
- [ ] Dataclasses or Pydantic instead of loose dicts and tuples
- [ ] Specific exceptions, no bare `except:`
- [ ] `logging` instead of debug `print`s
- [ ] `uv run ruff check --fix` and `uv run ruff format` clean, `uv run mypy` clean
- [ ] At least 3 pytest tests for the main logic

---

## Self-check (tick honestly before saying "done")
- [ ] I did the katas without search or AI (the REPL and `help()` only).
- [ ] I wrote down what I couldn't remember in `REFACTOR.md`.
- [ ] I refactored one old script and listed what changed.
- [ ] Kata 1 done. (Katas 2–3 and the refactor are a bonus.)

**Next:** [Day 43: Background tasks and workers](day-43-background-tasks.md)
