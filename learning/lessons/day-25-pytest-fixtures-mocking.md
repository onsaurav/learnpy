# Day 25: pytest Fixtures, Parametrization & Mocking

**Time:** 3 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up and Level 1 (parametrize) |
| 2 | Level 2 (fixtures, `tmp_path`) and Drill 1 |
| 3 | Level 3 (fakes, `monkeypatch`, mocks), then Drill 2 if time allows |

**Today you will:**
- Test 20 input/output pairs with one test function.
- Share setup between tests with fixtures, and test file code in a throw-away folder.
- Replace slow or external things (network, clock, randomness) in tests.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–24, answer before opening)
1. How does pytest find tests?
2. How do you test that `f()` raises `ValueError` with "empty" in the message?
3. What's the Arrange / Act / Assert pattern?
4. What is dependency injection (Day 21)?
5. What does `yield` inside a `@contextmanager` function separate (Day 13)?

<details><summary>Answers</summary>

1. Files `test_*.py`, functions `test_*`, classes `Test*`.
2. `with pytest.raises(ValueError, match="empty"): f()`
3. Set up the data, do the one action, check the result.
4. Giving an object its helpers from outside, so you can swap them (e.g. for fakes in tests).
5. The setup (before) from the cleanup (after).
</details>

---

## Level 1: Beginner: one test, many cases

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Parametrize** | Run the same test with different inputs. |
| **Fixture** | A function that prepares something a test needs, and cleans up after. |
| **Fake** | A simple working stand-in, e.g. an in-memory store instead of a database. |
| **Mock** | An object that records how it was called, so you can check the calls. |
| **Monkeypatch** | Temporarily replace something (a function, an env variable) during one test. |

### Step 1: Repetitive tests
```python
def test_grade_90() -> None:
    assert grade(90) == "A"
def test_grade_75() -> None:
    assert grade(75) == "B"
# ...and 8 more
```

### Step 2: `@pytest.mark.parametrize`
```python
import pytest

@pytest.mark.parametrize(
    ("score", "expected"),
    [
        (100, "A"),
        (90, "A"),
        (89, "B"),
        (70, "B"),
        (69, "C"),
        (0, "C"),
    ],
)
def test_grade(score: int, expected: str) -> None:
    assert grade(score) == expected
```
- The first argument names the parameters (a tuple of strings, or one string `"score,expected"`).
- The second is a list of tuples. Each tuple becomes **one separate test**.

✅ `uv run pytest -v` shows `test_grade[100-A] PASSED`, `test_grade[90-A] PASSED`, … six tests.
If one fails, the others still run, and the name tells you exactly which input failed.

### Step 3: Readable names with `ids` and `pytest.param`
```python
@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param("", 0, id="empty"),
        pytest.param("a b  c", 3, id="extra-spaces"),
    ],
)
def test_word_count(text: str, expected: int) -> None:
    assert word_count(text) == expected
```
Now `-v` shows `test_word_count[empty]` and `test_word_count[extra-spaces]`.

### Step 4: Parametrize errors too
```python
@pytest.mark.parametrize("bad", [-1, 101, 1000])
def test_grade_rejects_out_of_range(bad: int) -> None:
    with pytest.raises(ValueError):
        grade(bad)
```

---

## Level 2: Intermediate: fixtures

### Step 1: A fixture provides something
```python
@pytest.fixture
def cart() -> Cart:
    cart = Cart()
    cart.add("pen", 1.5, quantity=2)
    return cart

def test_total(cart: Cart) -> None:
    assert cart.total() == 3.0

def test_add_more(cart: Cart) -> None:
    cart.add("book", 10.0)
    assert cart.total() == 13.0
```
- A test **asks** for a fixture by naming it as a parameter. pytest calls the fixture and passes the result.
- Each test gets a **fresh** cart. `test_add_more` changing it doesn't affect `test_total`.

### Step 2: Setup and cleanup with `yield`
```python
@pytest.fixture
def db() -> Iterator[Database]:
    database = Database.connect(":memory:")
    yield database                  # the test runs here
    database.close()                # cleanup, even if the test failed
```
Same shape as `@contextmanager` (Day 13). `Iterator` comes from `collections.abc`.

### Step 3: Built-in fixtures
| Fixture | Gives you |
|---|---|
| `tmp_path` | A fresh, empty folder (`pathlib.Path`) for this test. Deleted automatically later. |
| `monkeypatch` | Temporarily replace attributes, env variables, dict items. Undone after the test. |
| `capsys` | Captured `print` output: `capsys.readouterr().out` |
| `caplog` | Captured log records (Day 26) |

```python
def test_save_notes(tmp_path: Path) -> None:
    store = NoteStore(tmp_path / "notes.json")
    store.add("hello")
    assert (tmp_path / "notes.json").exists()
```
No real files touched, nothing to clean up.

### Step 4: `conftest.py`: share fixtures between files
Put fixtures in a file named exactly `conftest.py` in the test folder. Every test file in that folder (and below)
can use them **without importing**. pytest finds it automatically.

### Fixture scope
`@pytest.fixture(scope="module")` creates it once per file instead of once per test. Use it only for expensive,
**read-only** things, because tests then share it.

---

## Level 3: Advanced: replacing the outside world

### Option 1 (best): inject a fake (Day 21)
```python
class FakeClock:
    def __init__(self, now: datetime) -> None:
        self.now_value = now
    def now(self) -> datetime:
        return self.now_value

def test_subscription_expired() -> None:
    clock = FakeClock(datetime(2027, 1, 1))
    sub = Subscription(end=date(2026, 12, 31), clock=clock)
    assert sub.status == "expired"
```
If your code accepts its helpers from outside, tests stay simple. **Design for this.**

### Option 2: `monkeypatch` when you can't inject
```python
import weather

def test_forecast_uses_api(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_fetch(city: str) -> dict[str, float]:
        return {"temp": 21.5}
    monkeypatch.setattr(weather, "fetch_raw", fake_fetch)
    assert weather.forecast("Paris") == "21.5°C in Paris"
```
| Call | Replaces |
|---|---|
| `monkeypatch.setattr(module, "name", value)` | a function or attribute |
| `monkeypatch.setenv("API_KEY", "test")` / `delenv` | an environment variable |
| `monkeypatch.setitem(d, "key", value)` | a dict item |
| `monkeypatch.chdir(tmp_path)` | the working directory |

⚠️ Patch the name **where it's used**. If `weather.py` does `from api import fetch_raw`, patch `weather.fetch_raw`, not `api.fetch_raw`.

### Option 3: `unittest.mock` to check **calls**
```python
from unittest.mock import Mock

def test_order_sends_email() -> None:
    mailer = Mock()
    service = OrderService(mailer=mailer)
    service.place(order_id=7, email="ada@example.com")
    mailer.send.assert_called_once_with("ada@example.com", "Order 7 confirmed")
```
| Mock feature | Use |
|---|---|
| `Mock()` | accepts any attribute and call, and records everything |
| `m.method.return_value = 5` | what a call returns |
| `m.method.side_effect = ConnectionError("down")` | raise when called |
| `m.method.side_effect = [1, 2, ConnectionError()]` | a different result per call |
| `m.method.assert_called_once_with(...)` | check the call |
| `m.method.call_count` · `m.method.call_args_list` | how often, with what |
| `Mock(spec=RealClass)` | only allows attributes the real class has: catches typos |

> 🧠 Prefer **fakes** for state ("what's stored now?") and **mocks** for interactions ("was e-mail sent once?").
> Too many mocks make tests break whenever you refactor.

---

## Level 4: Expert: professional notes
- **Mock at the boundaries only** (HTTP, clock, file system, randomness). Never mock your own small functions; test them for real.
- **`autospec`**: `unittest.mock.create_autospec(func)` copies the real signature, so wrong arguments fail the test.
- **`pytest.mark.parametrize` stacks:** two decorators give every combination (cross product).
- **Fixtures can use fixtures**, and can be parametrized: `@pytest.fixture(params=["sqlite", "memory"])` runs every
  dependent test once per backend. Great for your Day 21 storage protocol.
- **`@pytest.mark.slow`**: register custom markers in `pyproject.toml` and select with `-m "not slow"`.
- **Determinism:** inject `random.Random(seed)` and a clock. A test that fails 1 in 50 runs ("flaky") is worse than no test.
- **Property-based testing** (`hypothesis` library) generates hundreds of inputs for you and finds edge cases you didn't think of.

---

## Pitfalls
- **Calling a fixture directly** (`cart()`) → error. Ask for it as a parameter.
- **Patching in the wrong module** → the real function still runs.
- **A `Mock` without `spec`** happily accepts `mailer.sned(...)` (typo). The test passes, the code is wrong.
- **Shared mutable fixtures with `scope="module"`**: one test changes it, another test breaks.
- **Parametrize names not matching parameters** → `function uses no argument 'x'`.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Parametrize | `@pytest.mark.parametrize(("a", "b"), [(1, 2), (3, 4)])` · `pytest.param(..., id="name")` |
| Fixture | `@pytest.fixture` + `def thing() -> T: return ...` · test asks: `def test_x(thing: T)` |
| Cleanup | `yield value` then cleanup code |
| Share | `conftest.py` (no import needed) |
| Built-ins | `tmp_path` `monkeypatch` `capsys` `caplog` |
| Patch | `monkeypatch.setattr(module, "name", fake)` · `setenv` · patch where it's **used** |
| Mock | `Mock(spec=X)` · `.return_value` · `.side_effect` · `.assert_called_once_with(...)` |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. `from unittest.mock import Mock; m = Mock(); m.anything(1)`. What is returned?
2. What does `m.anything.call_args` show?
3. `m = Mock(spec=str); m.upper(); m.uper()`. What happens on the second call?
4. Run `uv run pytest --fixtures` in a test folder. Find `tmp_path`.
5. What does `Mock(side_effect=[1, 2])` return on the third call?

<details><summary>Answers</summary>

1. Another `Mock`.
2. `call(1)`.
3. `AttributeError: Mock object has no attribute 'uper'`.
4. It lists every available fixture with its docs.
5. It raises `StopIteration`.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/day25/`. All the logic is yours. Run with `uv run pytest practice/day25 -v`.

### Drill 1: Beginner: `practice/day25/shipping.py` + `practice/day25/test_shipping.py`
**Goal:** one parametrized test covering a rule table.

`shipping_cost(weight_kg: float, country: str, express: bool = False) -> float`:
- Domestic (`"DE"`): up to 1 kg 4.99, up to 5 kg 7.99, above 5 kg 12.99.
- EU (`"FR"`, `"IT"`, `"NL"`): double the domestic price.
- Anything else: `ValueError("no shipping to XX")`. Weight ≤ 0 or > 30: `ValueError`.
- `express` adds 50%, rounded to 2 decimals.

One parametrized test with **at least 10** cases (with `id`s), and one parametrized test for the errors.

<details><summary>Hint 1</summary>Include the edges: exactly 1, exactly 5, exactly 30, and just above.</details>
<details><summary>Hint 2</summary>Floats: compare with `pytest.approx`.</details>
<details><summary>Hint 3</summary>For errors, parametrize `(weight, country, message)` and use `match=message`.</details>

### Drill 2: Intermediate: `practice/day25/notes_repo.py` + `practice/day25/test_notes_repo.py` + `practice/day25/conftest.py`
**Goal:** test a file-based repository with fixtures.

`NotesRepo(path: Path)` stores notes in a JSON file: `add(title, body) -> int` (returns an id), `get(id)`, `search(word)`, `delete(id)`.
1. A `repo` fixture in `conftest.py` using `tmp_path`.
2. A `filled_repo` fixture built **on top of** `repo`, with 3 notes.
3. Tests: add and get, ids increase, search is case-insensitive, deleting a missing id raises `KeyError`,
   and **data survives** creating a new `NotesRepo` on the same file.
4. A `capsys` test for a `print_all(repo)` function.

<details><summary>Hint 1</summary>A fixture can take another fixture as a parameter, exactly like a test.</details>
<details><summary>Hint 2</summary>For "survives", create a second `NotesRepo(path)` with the same path inside the test.</details>
<details><summary>Hint 3</summary>`capsys.readouterr().out.splitlines()` gives the printed lines.</details>

### Drill 3: Advanced: `practice/day25/weather_service.py` + `practice/day25/test_weather_service.py`
**Goal:** test a service that depends on the network and the clock, without either.

`WeatherService(client, clock, cache_minutes=10)`:
- `client` follows a protocol `WeatherClient` with `fetch(city: str) -> float` (the temperature).
- `current(city)` returns the temperature, using a cached value if it's younger than `cache_minutes`.
- If `fetch` raises `ConnectionError`, return the last cached value (even if old) or raise `WeatherUnavailable`.

Tests:
1. With a `Mock(spec=...)` client: the second call within 10 minutes doesn't call `fetch` again (`call_count`).
2. With a `FakeClock` you move forward: after 11 minutes, `fetch` is called again.
3. With `side_effect`: network down → old value returned; network down and no cache → `WeatherUnavailable`.
4. One test using `monkeypatch.setenv` for a `WEATHER_CACHE_MINUTES` setting read by a `from_env()` class method.

<details><summary>Hint 1</summary>Store `(value, fetched_at)` per city in a dict.</details>
<details><summary>Hint 2</summary>`FakeClock.advance(minutes)` adds a `timedelta` to its stored time.</details>
<details><summary>Hint 3</summary>`side_effect = [21.0, ConnectionError()]` gives a value first, then fails.</details>

### Expert stretch goals (optional)
1. Parametrize a fixture over your Day 21 `InMemoryStorage` and `JsonFileStorage`, so every storage test runs on both.
2. `uv add --dev hypothesis` and write a property test: `shipping_cost` never returns less than 4.99 for valid input.
3. Use `create_autospec` for the client and show a test catching a wrong argument.

---

## Self-check (tick honestly before saying "done")
- [ ] I can parametrize a test with ids **without looking at this page**.
- [ ] I can write a fixture with `yield` cleanup and share it via `conftest.py`.
- [ ] I can use `tmp_path` and `monkeypatch`.
- [ ] I know when to use a fake and when a mock.
- [ ] I know to patch a name where it's used.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Review 4](review-4-days-17-25.md), then [Day 26: Logging and typed configuration](day-26-logging-settings.md)
