# Review 4: Days 17–25

**Time:** 1 sitting of about 45 min

This review covers classes, dataclasses, dunders, typing, protocols, enums and `match`, Pydantic and pytest.
No new material. The goal is to find what you've already forgotten, while it's still easy to fix.

**Rules:** no lesson pages, no old code, no AI. `help()` and `dir()` are allowed.

---

## Part 1: Quiz (15 min)
Answer on paper or in a comment. Then check.

1. What does `a.deposit(5)` become, written with the class name?
2. In a property setter for `balance`, which attribute stores the real value?
3. How do you give a dataclass a list field? How do you make it immutable?
4. Which dunders does `for x in obj` and `x in obj` use?
5. Why does writing `__eq__` make objects unhashable?
6. Write the type hint for "a function taking two ints and returning a str".
7. Does a class have to inherit from a `Protocol` to match it?
8. In `match`, what's the difference between `case NEW:` and `case Status.NEW:`?
9. Which Pydantic method parses JSON text into a model?
10. How do you test that `f()` raises `ValueError` containing "empty"?
11. How do you run one test function with 5 different inputs?
12. Which built-in fixture gives you a throw-away folder?

<details><summary>Answers</summary>

1. `Account.deposit(a, 5)`
2. `self._balance` (underscore), not `self.balance`, which would call the setter again.
3. `field(default_factory=list)`. `@dataclass(frozen=True)`.
4. `__iter__` and `__contains__`.
5. Equal objects must have equal hashes. Python can't guarantee that for your `__eq__`, so it sets `__hash__ = None`.
6. `Callable[[int, int], str]`
7. No. It matches by structure (its methods).
8. `case NEW:` captures anything into a variable called `NEW`. `case Status.NEW:` compares with the enum member.
9. `Model.model_validate_json(text)`
10. `with pytest.raises(ValueError, match="empty"): f()`
11. `@pytest.mark.parametrize(...)`
12. `tmp_path`
</details>

**Score:** 10 or more is solid. For each miss, reread that day's cheat sheet only.

---

## Part 2: Build from a blank file (25 min)
Create `practice/review4/library.py` and `practice/review4/test_library.py`. Set a timer.

1. `Genre(StrEnum)` with at least 3 genres.
2. `Book`: a frozen dataclass with `isbn`, `title`, `genre`, `year`. `__post_init__` rejects years before 1450 or in the future.
3. `Library`: a container class. `len(lib)`, `isbn in lib`, `for book in lib`, `lib.add(book)` (duplicate ISBN → `ValueError`).
4. A `BookSource` protocol with `books() -> list[Book]`, and `Library.import_from(source)`.
5. `describe(book) -> str` with `match`: old books (before 1900), by genre, and a default.
6. Tests: parametrize `describe`, a `library` fixture with 3 books, a fake `BookSource`, and the duplicate error with `match=`.

`uv run mypy --strict practice/review4` and `uv run pytest practice/review4` must both pass.

Got stuck? Write a comment with **what** you couldn't remember, and go on. That's useful information.

---

## Part 3: Weak spots (5 min)
Tell your AI tutor which questions you missed and where you got stuck in Part 2. They go into **Weak Spots** in
`learning/PROGRESS.md` and come back in later warm-ups.

---

## Self-check
- [ ] Quiz done and checked.
- [ ] `library.py` written from memory, with type hints, and its tests pass.
- [ ] Weak spots reported.

**Next:** [Day 26: Logging and typed configuration](day-26-logging-settings.md)
