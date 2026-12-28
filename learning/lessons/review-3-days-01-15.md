# Review 3: Days 01–15

**Time:** 1 sitting of about 45 min

| Part | Time |
|---|---|
| Quiz | 20 min |
| Three things from memory | 20 min |
| Cheat sheets | 5 min |

This is your last stop before the Day 16 checkpoint.

---

## Part 1: Quiz (20 min)
Write your answers down **before** you open any of them. Don't use the REPL.

1. What does `"report.csv".removesuffix(".csv")` give?
2. What do `is` and `==` compare?
3. Can `(1, [2])` be a dict key? Why?
4. What does `"" or "x"` give?
5. Turn a list of words into a dict of word → length.
6. Why is `None` used as a default instead of `[]`?
7. When does `except` run, and when does `else` run?
8. Which argument should every text `open` have?
9. What does `(?P<year>\d{4})` do?
10. How do you get the current time in UTC?
11. What does `defaultdict(list)` do for a missing key?
12. What is the difference between an iterable and an iterator?
13. What must go around the `yield` in a `@contextmanager` function?
14. What does `@retry(3)` above `def load` mean, written without the `@`?
15. How do you run the package `shop`?

<details><summary>Answers</summary>

1. `'report'`
2. `is`: the same object. `==`: equal values.
3. No. It contains a list, so it isn't hashable.
4. `'x'`
5. `{w: len(w) for w in words}`
6. A default is created only once, so a list would be shared by all calls.
7. `except` when that error happened. `else` when no error happened.
8. `encoding="utf-8"`
9. Matches 4 digits and stores them in a group called `year`.
10. `datetime.now(UTC)`
11. Creates an empty list, stores it under the key, and returns it.
12. You can loop over an iterable. An iterator remembers the position and is used up.
13. `try` / `finally`
14. `load = retry(3)(load)`
15. `uv run python -m shop`, from the folder that contains it.
</details>

**Score:** 12 or more means you're ready for the checkpoint. Below that, repeat your weakest days first.

---

## Part 2: Three things from memory (20 min)
Create `practice/review3/from_memory.py`. No lesson pages and no old code:

1. **A generator** `chunks(items, size)` that yields lists of at most `size` elements.
2. **A context manager** `banner(title)` that prints a line before and after the block, even if the block fails.
3. **A decorator** `count_calls` that counts how often a function was called and shows the count.

Then use all three together: loop over the chunks inside a banner, and call a decorated function for each chunk.

Got stuck? Write a comment with **what** you couldn't remember, and go on. That's useful information.

---

## Part 3: Cheat sheets (5 min)
1. Pick your 3 weakest topics.
2. Reread only their cheat sheets.
3. Tell your tutor your quiz score and your 3 topics.

---

## Self-check
- [ ] I did the quiz without the REPL.
- [ ] I wrote at least two of the three from memory.
- [ ] My tutor knows my 3 weakest topics.

**Next:** Day 16, the checkpoint.
