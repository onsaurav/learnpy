# Day 24: Testing with pytest: Assertions & Exceptions

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2 |
| 2 | Level 3, Drill 1, then Drill 2 if time allows |

**Today you will:**
- Write tests as plain functions with plain `assert`.
- Run them with `pytest` and read its failure reports.
- Test that your code raises the right error with the right message.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–23, answer before opening)
1. What does `ValidationError.errors()` return?
2. How do you raise an error with a message and keep the original cause?
3. What does `if __name__ == "__main__":` prevent when a file is imported?
4. Which method makes a Pydantic model from JSON text?
5. Why are floats like `0.1 + 0.2` tricky to compare?

<details><summary>Answers</summary>

1. A list of dicts, one per problem, with `loc`, `msg` and `type`.
2. `raise MyError("message") from error`
3. The code under it running on import.
4. `Model.model_validate_json(text)`
5. They're stored in binary, so `0.1 + 0.2` is `0.30000000000000004`, not exactly `0.3`.
</details>

---

## Level 1: Beginner: your first test

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Test** | A small function that runs your code and checks the result. |
| **Assertion** | A check: `assert result == 5`. If it's false, the test fails. |
| **Test discovery** | How pytest finds tests: files named `test_*.py`, functions named `test_*`. |
| **Pass / Fail / Error** | Passed all checks / an assert was false / something crashed. |
| **Regression** | A bug that comes back. Tests stop that from happening silently. |

### Setup (already done on Day 01)
`pytest` is a dev dependency. Check with `uv run pytest --version`.

### Step 1: The code and its test
`practice/day24/demo/prices.py`:
```python
def add_tax(amount: float, rate: float = 0.2) -> float:
    return round(amount * (1 + rate), 2)
```
`practice/day24/demo/test_prices.py`:
```python
from prices import add_tax

def test_add_tax_default_rate() -> None:
    assert add_tax(100) == 120.0

def test_add_tax_custom_rate() -> None:
    assert add_tax(50, rate=0.1) == 55.0
```

### Step 2: Run it
```powershell
uv run pytest practice/day24/demo
```
✅ You should see:
```
collected 2 items
practice\day24\demo\test_prices.py ..                         [100%]
========================= 2 passed in 0.01s =========================
```
Each `.` is a passed test. `F` is a failure, `E` is an error.

`from prices import add_tax` works because pytest adds the test file's folder to `sys.path` (Day 15).

### Step 3: Make it fail on purpose
Change the first test to `assert add_tax(100) == 121.0` and run again:
```
    def test_add_tax_default_rate() -> None:
>       assert add_tax(100) == 121.0
E       assert 120.0 == 121.0
E        +  where 120.0 = add_tax(100)
```
pytest **rewrites** your plain `assert` to show both sides and where each value came from.
No special `assertEqual` methods needed. Change it back.

### Step 4: Useful run options
| Command | Does |
|---|---|
| `uv run pytest -v` | one line per test, with its name |
| `uv run pytest -x` | stop at the first failure |
| `uv run pytest -k tax` | run only tests whose name contains `tax` |
| `uv run pytest path/test_x.py::test_name` | run one test |
| `uv run pytest --lf` | rerun only the last failures |
| `uv run pytest -s` | show `print` output (normally hidden) |

---

## Level 2: Intermediate: what good tests look like

### Arrange, Act, Assert
```python
def test_cart_total_with_two_items() -> None:
    # Arrange: set up the data
    cart = Cart()
    cart.add("pen", 1.5, quantity=2)
    cart.add("book", 12.0)
    # Act: do the one thing being tested
    total = cart.total()
    # Assert: check the result
    assert total == 15.0
```
One behaviour per test. The **name** says what behaviour: `test_<thing>_<situation>_<expected>`.

### Comparing many kinds of values
| Check | Write |
|---|---|
| equal | `assert result == expected` |
| true / false | `assert user.is_active` · `assert not errors` |
| contains | `assert "ada" in names` |
| same object | `assert result is None` |
| type | `assert isinstance(result, Money)` |
| whole structures | `assert result == {"a": [1, 2], "b": None}` — pytest shows a diff |

### Floats: `pytest.approx`
```python
import pytest

def test_float_sum() -> None:
    assert 0.1 + 0.2 == pytest.approx(0.3)
```
`approx` allows a tiny relative difference. It also works on lists and dicts of floats.

### Test the edges, not just the middle
For a function that accepts quantities 1–99, test: 1, 99 (edges), 0 and 100 (just outside), a normal value, and wrong types.
Most bugs live at the edges.

---

## Level 3: Advanced: testing errors

### `pytest.raises`
```python
import pytest

def withdraw(balance: int, amount: int) -> int:
    if amount > balance:
        raise ValueError(f"insufficient funds: need {amount}, have {balance}")
    return balance - amount

def test_withdraw_too_much_raises() -> None:
    with pytest.raises(ValueError, match="insufficient funds"):
        withdraw(10, 50)
```
- The test **passes** only if the block raises `ValueError`.
- `match=` is a **regex** (Day 10) searched in the error message. Escape special characters with `re.escape(...)`.
- If nothing is raised: `Failed: DID NOT RAISE <class 'ValueError'>`.

### Inspect the error object
```python
def test_withdraw_error_details() -> None:
    with pytest.raises(ValueError) as exc_info:
        withdraw(10, 50)
    assert "need 50" in str(exc_info.value)
```
`exc_info.value` is the actual exception. Check its attributes, e.g. `exc_info.value.errors()` for a Pydantic error.

### Group related tests in a class
```python
class TestWithdraw:
    def test_normal(self) -> None:
        assert withdraw(10, 3) == 7

    def test_exact_balance(self) -> None:
        assert withdraw(10, 10) == 0
```
No inheritance needed. The class name must start with `Test`, and it must not have `__init__`.

### Where test files live
| Layout | Use |
|---|---|
| `test_x.py` next to `x.py` | small scripts, these drills |
| a `tests/` folder next to the package | real projects (Day 30, capstone) |

⚠️ **Two test files with the same name in different folders** (`day24/test_cart.py` and `day25/test_cart.py`)
confuse pytest when you run both at once: `import file mismatch`. Give each test file a unique name.

---

## Level 4: Expert: professional notes
- **Test behaviour, not implementation.** Test what a function returns or changes, not which helpers it calls. Then you can refactor freely.
- **Fast tests get run.** Unit tests should take milliseconds. Slow things (network, real databases) are faked or kept for integration tests (Day 41).
- **A failing test first** (test-driven development) proves the test can fail. A test that has never failed might test nothing.
- **Coverage** (`pytest-cov`, Day 30) shows which lines ran. 100% coverage doesn't mean 100% correct, but 40% means many unchecked lines.
- **`pyproject.toml` config:**
  ```toml
  [tool.pytest.ini_options]
  testpaths = ["tests"]
  addopts = "-ra"
  ```
  `-ra` prints a short summary of everything that wasn't a plain pass.
- **`assert` in normal code** can be disabled with `python -O`. Use it only in tests, and raise real errors in program code.
- **`pytest.fail("reason")`**, **`pytest.skip("reason")`** and `@pytest.mark.skipif(...)` exist for special cases.

---

## Pitfalls
- **The file or function doesn't start with `test_`** → pytest silently collects 0 tests.
- **`with pytest.raises(...)` around too much code:** the error might come from the setup, not the line you mean. Keep only the one call inside.
- **`match=` with special characters** like `(`, `$` or `.`: they're regex. Use `re.escape(text)`.
- **Comparing floats with `==`** → use `pytest.approx`.
- **Tests that depend on each other's order.** Each test must work alone (`-k`, `--lf` run them alone).

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Discovery | files `test_*.py` · functions `test_*` · classes `Test*` (no `__init__`) |
| Run | `uv run pytest` · `-v` `-x` `-k name` `--lf` `-s` · `file.py::test_name` |
| Check | `assert a == b` · `assert x in y` · `assert x is None` |
| Floats | `assert x == pytest.approx(0.3)` |
| Errors | `with pytest.raises(ValueError, match="regex"):` |
| Error details | `with pytest.raises(E) as exc_info:` → `exc_info.value` |
| Shape | Arrange → Act → Assert · one behaviour per test |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. Run `uv run pytest --help` and find the option that shows the 5 slowest tests.
2. What does `pytest.approx(0.3)` look like when printed?
3. What happens if a test function returns a value instead of asserting?
4. What does pytest print for `assert [1, 2, 3] == [1, 2, 4]`?
5. What does `uv run pytest --collect-only practice/day24` show?

<details><summary>Answers</summary>

1. `--durations=5`.
2. `0.3 ± 3.0e-07`.
3. It passes, with a warning in recent versions. Tests must `assert`, not return.
4. The index of the first difference and a diff of both lists.
5. The list of tests it found, without running them.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/day24/`. All the logic is yours. Run with `uv run pytest practice/day24 -v`.

### Drill 1: Beginner: `practice/day24/calc.py` + `practice/day24/test_calc.py`
**Goal:** test a small calculator, including its errors.

`calc.py` has: `add(a, b)`, `divide(a, b)` (raises `ZeroDivisionError("cannot divide by zero")`), `average(numbers)`
(raises `ValueError("no numbers")` for an empty list), and `percent(part, whole)` rounded to 1 decimal.

Write at least **8** tests: normal values, edges, negative numbers, floats with `approx`, and every error with `match=`.
All pass. Then break `average` on purpose and check that a test catches it.

<details><summary>Hint 1</summary>`from calc import add, divide, average, percent` at the top of the test file.</details>
<details><summary>Hint 2</summary>`average([0.1, 0.2])` is a good `approx` case.</details>
<details><summary>Hint 3</summary>For `percent`, test a case that rounds: `percent(1, 3)` → `33.3`.</details>

### Drill 2: Intermediate: `practice/day24/password_rules.py` + `practice/day24/test_password_rules.py`
**Goal:** test a validator that explains **why** a password is rejected.

`check_password(pw: str) -> None` raises `WeakPasswordError` (your own exception, Day 08) with a message listing **every**
broken rule: at least 10 characters, a digit, an upper-case letter, a lower-case letter, no spaces.
For example: `"password too short; needs a digit; needs an upper-case letter"`.

Tests: one valid password; one test per rule (only that rule broken); one with three broken rules, checking all three
are in the message; the exact edge of 9 and 10 characters. Group them in a `TestCheckPassword` class.

<details><summary>Hint 1</summary>Collect problems in a list, and raise once at the end if the list isn't empty.</details>
<details><summary>Hint 2</summary>`any(ch.isdigit() for ch in pw)` (Day 05).</details>
<details><summary>Hint 3</summary>To check several messages, use `exc_info.value` and `in` for each part.</details>

### Drill 3: Advanced: `practice/day24/bank.py` + `practice/day24/test_bank.py`
**Goal:** test a small domain model thoroughly.

`bank.py`: a frozen `Money(cents, currency)` dataclass (Day 18), and an `Account` with `deposit`, `withdraw` and
`transfer(to, money)`. Rules: no negative amounts, no mixing currencies, no overdraft, and a failed transfer must change **neither** account.

Write tests for every rule, for the "nothing changed after a failed transfer" guarantee, and for `repr` and equality
of `Money`. Aim for 12+ tests. Then run `uv run pytest practice/day24 --durations=3`.

<details><summary>Hint 1</summary>A helper function in the test file (not a test) can build two accounts with set balances.</details>
<details><summary>Hint 2</summary>To check "nothing changed", save both balances before the failing call, and compare after.</details>
<details><summary>Hint 3</summary>In `transfer`, check everything **before** changing anything.</details>

### Expert stretch goals (optional)
1. Write the tests for `password_rules` **before** the code. Run them red, then make them green.
2. Add `[tool.pytest.ini_options]` with `addopts = "-ra"` to `pyproject.toml` and see what changes.
3. Test your Day 23 `webhook.py` models: valid payload, each broken field, and the error locations.

---

## Self-check (tick honestly before saying "done")
- [ ] I can write a test file and run it with pytest **without looking at this page**.
- [ ] I can read a pytest failure and find what was compared.
- [ ] I can test that an error is raised with the right message.
- [ ] I use `pytest.approx` for floats.
- [ ] I know which edge cases to test.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 25: Fixtures, parametrize and mocking](day-25-pytest-fixtures-mocking.md)
