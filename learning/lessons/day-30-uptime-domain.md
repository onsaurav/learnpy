# Day 30: Mini-Project A: Uptime Monitor, Part 1 (Domain & Tests)

**Time:** 3 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 (the plan) and Drill 1 (models) |
| 2 | Level 2 and Drill 2 (the evaluation logic) |
| 3 | Level 3, Drill 3 (100% test coverage) |

**Today you will:**
- Plan a small real project before writing code: folders, models, interfaces.
- Write the "brain" of the program as pure functions, with no network and no files.
- Test it until every line is covered.

Tomorrow (Day 31) you connect it to the real world: HTTP checks, a database and a CLI.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–29, answer before opening)
1. What's the difference between a Pydantic model and a dataclass, and when do you use which?
2. Why does a service depend on a Protocol instead of a concrete class?
3. What does `pytest.approx` solve?
4. What does `@pytest.fixture` with `yield` do?
5. Which `StrEnum` feature makes it good for JSON?

<details><summary>Answers</summary>

1. Pydantic validates and converts outside data at runtime. Dataclasses hold trusted internal data.
2. So you can swap the real object for a fake in tests, or change the implementation later.
3. Comparing floats that differ by tiny rounding errors.
4. Sets something up, gives it to the test, then cleans up afterwards.
5. Its members **are** strings, so they serialise as plain text.
</details>

---

## Level 1: Beginner: the plan

### What we're building
A command-line tool that checks a list of websites, records whether they answered and how fast, and reports:
```
Site                    Status     Uptime   p95 latency
https://example.com     UP         100.0%   180 ms
https://slow.example    DEGRADED    98.0%   1450 ms
https://down.example    DOWN        40.0%   -
```

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Domain** | The core ideas of the problem: sites, checks, results, status. |
| **Domain logic** | The rules: "3 failures in a row means DOWN". No I/O. |
| **I/O** | Input/output: network, files, databases, the terminal. |
| **Uptime** | The percentage of checks that succeeded. |
| **Latency** | How long a response took. |
| **p95** | The 95th percentile: 95% of responses were this fast or faster. |
| **Coverage** | Which lines of code ran during the tests. |

### The design rule for this project
> 🧠 **Keep the domain pure.** `models.py` and `evaluate.py` never import `httpx`, `sqlite3` or `typer`.
> They receive data and return data. That's why they're fast and easy to test.

### The folder layout
```
practice/uptime/
    conftest.py            ← empty is fine; lets pytest import the `uptime` package
    sites.json             ← the config: which sites, thresholds
    uptime/
        __init__.py
        models.py          ← Day 30: Pydantic models and enums
        protocols.py       ← Day 30: Checker and HistoryStore protocols
        evaluate.py        ← Day 30: pure functions: results → report
        config.py          ← Day 30: load and validate sites.json
        checker.py         ← Day 31: real HTTP checks (httpx)
        storage.py         ← Day 31: SQLite history
        cli.py             ← Day 31: Typer commands + Rich table
        __main__.py        ← Day 31: `python -m uptime`
    tests/
        test_models.py     ← Day 30
        test_evaluate.py   ← Day 30
        test_config.py     ← Day 30
        test_checker.py    ← Day 31
        test_storage.py    ← Day 31
        test_cli.py        ← Day 31
```
Run everything from the project root folder `learnpy`:
```powershell
uv run pytest practice/uptime
```
A `conftest.py` in `practice/uptime/` makes pytest add that folder to `sys.path`, so tests can `import uptime` (Day 15).

### Setup (once)
```powershell
uv add --dev pytest-cov
```

---

## Level 2: Intermediate: the domain

### The models (Drill 1 builds these)
| Model | Fields | Rules |
|---|---|---|
| `Status` (`StrEnum`) | `UP`, `DEGRADED`, `DOWN`, `UNKNOWN` | |
| `Site` | `url: HttpUrl`, `name`, `expected_status: int = 200`, `timeout_s: float` | timeout 0.5–30 |
| `Thresholds` | `slow_ms: int = 1000`, `down_after_failures: int = 3`, `degraded_below_pct: float = 99.0` | all positive |
| `MonitorConfig` | `sites: list[Site]`, `thresholds: Thresholds` | at least 1 site, unique URLs |
| `CheckResult` | `url`, `checked_at: datetime`, `ok: bool`, `status_code: int \| None`, `latency_ms: float \| None`, `error: str \| None` | if `ok`, latency is required |
| `SiteReport` | `url`, `status: Status`, `uptime_pct: float`, `p95_ms: float \| None`, `checks: int`, `last_error: str \| None` | |

All models frozen (`model_config = ConfigDict(frozen=True)`): results are facts, they never change.

### The interfaces (`protocols.py`)
```python
class Checker(Protocol):
    def check(self, site: Site) -> CheckResult: ...

class HistoryStore(Protocol):
    def add(self, result: CheckResult) -> None: ...
    def recent(self, url: str, limit: int) -> list[CheckResult]: ...
```
Tomorrow's real checker and database will match these shapes. Today, your tests use fakes.

### The rules (`evaluate.py`, Drill 2)
Given the recent results for **one** site (newest last) and the thresholds:
1. No results → `UNKNOWN`.
2. The last `down_after_failures` results all failed → `DOWN`.
3. Otherwise, if uptime < `degraded_below_pct`, or p95 latency > `slow_ms` → `DEGRADED`.
4. Otherwise → `UP`.

---

## Level 3: Advanced: percentiles and coverage

### Computing p95 with the standard library
```python
from statistics import quantiles

latencies = [120.0, 130.0, 900.0, 140.0]
quantiles(latencies, n=100)[94]      # the 95th percentile
```
`quantiles(..., n=100)` returns 99 cut points. Index 94 is p95. With **no** values it raises `StatisticsError`
(since Python 3.13, a single value is allowed). Decide what an empty list means for your report.

### Measuring coverage
```powershell
uv run pytest practice/uptime --cov=uptime --cov-report=term-missing
```
✅ A table per file, with a `Missing` column listing line numbers no test ran:
```
Name                   Stmts   Miss  Cover   Missing
uptime/evaluate.py        28      2    93%   41, 47
```
Write a test that reaches each missing line, then run again. Today's goal: **100% for `models.py`, `evaluate.py`, `config.py`**.

> 🧠 Coverage shows what's **untested**, not what's correct. A covered line can still be wrong. Use it to find gaps.

### Test data builders
Many tests need `CheckResult`s. A tiny helper in `tests/` keeps them short:
```python
def result(ok: bool, latency: float | None = 100.0, minute: int = 0) -> CheckResult: ...
```
Every test then reads like the rule it checks: `[result(True), result(False), result(False), result(False)]` → `DOWN`.

---

## Level 4: Expert: professional notes
- **"Functional core, imperative shell":** pure logic in the middle, I/O around the edges. Today is the core; Day 31 is the shell.
- **Time is an input.** Never call `datetime.now()` inside `evaluate.py`. Pass times in, or inject a clock (Day 25).
- **Validate config at startup** (Pydantic), so a typo in `sites.json` fails immediately with a clear message, not at 3 a.m.
- **Branch coverage** (`--cov-branch`) also checks that both sides of every `if` ran. Stricter and more useful.
- **`[tool.coverage.report] fail_under = 100`** in `pyproject.toml` makes the test run fail below 100%. Use it only for small, pure modules.
- **Naming:** a module per concept (`models`, `evaluate`), not per type (`classes`, `utils`).

---

## Pitfalls
- **Importing `httpx` in `evaluate.py`** "just for a type". That breaks the pure-core rule. The models are enough.
- **Tests that call the real internet** today. Everything is fake until Day 31.
- **`quantiles` with an empty list** → `StatisticsError`. Handle it (no successful checks → `None`).
- **Comparing floats exactly** in percentage tests → `pytest.approx`.
- **`No module named 'uptime'`** in tests → the `conftest.py` is missing from `practice/uptime/`, or you're running pytest on the wrong folder.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Layout | `uptime/` package · `tests/` · `conftest.py` at the project root folder |
| Pure core | models + evaluate: no `httpx`, `sqlite3`, `typer`, `now()` |
| Interfaces | `Checker.check(site)` · `HistoryStore.add/recent` |
| Status rules | none → UNKNOWN · last N failed → DOWN · low uptime or slow p95 → DEGRADED · else UP |
| p95 | `statistics.quantiles(values, n=100)[94]` (empty list → `StatisticsError`) |
| Coverage | `uv run pytest practice/uptime --cov=uptime --cov-report=term-missing` |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. What does `statistics.quantiles([1, 2], n=100)[94]` give?
2. What happens with `HttpUrl` when you give `"example.com"` without `https://`?
3. What does `str(Site(url="https://a.com", ...).url)` look like? Is there a trailing `/`?
4. What does `--cov-branch` add to the report?
5. Can a frozen Pydantic model be put in a `set`?

<details><summary>Answers</summary>

1. `2.85`: with the default "exclusive" method, results above the largest value are possible. `method="inclusive"` gives `1.95`.
2. A validation error: "Input should be a valid URL, relative URL without a base". A URL needs a scheme.
3. `'https://a.com/'`: Pydantic normalises it with a trailing slash. Remember this when comparing URLs.
4. A `Branch` and `BrPart` column: how many `if` branches exist and how many were only partly taken.
5. Yes. Frozen models are hashable.
</details>

---

## Drills (write every line yourself, no copy-paste)

Everything goes in `practice/uptime/`. All the logic is yours.

### Drill 1: Beginner: `uptime/models.py` + `tests/test_models.py`
**Goal:** the domain models, fully validated.

Write all models from Level 2 with their rules. Tests:
- valid objects for each model;
- each rule broken once (`pytest.raises(ValidationError)`);
- `MonitorConfig` with duplicate URLs fails;
- a `CheckResult` with `ok=True` and no latency fails;
- models are frozen.

<details><summary>Hint 1</summary>Cross-field rules (`ok` vs latency, unique URLs) need `@model_validator(mode="after")` (Day 23).</details>
<details><summary>Hint 2</summary>Unique URLs: compare `len(urls)` with `len(set(urls))`.</details>
<details><summary>Hint 3</summary>A parametrized test can try several invalid inputs for one model (Day 25).</details>

### Drill 2: Intermediate: `uptime/evaluate.py` + `uptime/protocols.py` + `tests/test_evaluate.py`
**Goal:** the status rules as pure functions.

1. `uptime_pct(results) -> float`, `p95_latency(results) -> float | None` (only successful checks count),
   `evaluate(url, results, thresholds) -> SiteReport`.
2. `run_checks(config, checker, store) -> list[SiteReport]`: checks every site with the checker, stores each result,
   then evaluates the recent history (last 50) per site. It uses only the protocols.
3. Tests for every rule, using a builder helper. Test `run_checks` with a `FakeChecker` (returns prepared results per URL)
   and an in-memory `FakeStore`.

<details><summary>Hint 1</summary>Check the rules in the order of Level 2. The first rule that applies wins.</details>
<details><summary>Hint 2</summary>Consider `method="inclusive"` so p95 never exceeds the slowest real check. Test the 0- and 1-check cases.</details>
<details><summary>Hint 3</summary>`FakeChecker` can hold a dict `url → list of results` and pop one per call.</details>

### Drill 3: Advanced: `uptime/config.py` + `tests/test_config.py` + `sites.json` + 100% coverage
**Goal:** load the config safely, and cover every line.

1. `load_config(path: Path) -> MonitorConfig`. A missing file, bad JSON and invalid data each raise your own `ConfigError`
   with a one-line message (no traceback for users), chained with `from`.
2. Write `sites.json` with 3 real sites (e.g. `https://example.com`, `https://httpbin.org/status/200`, `https://httpbin.org/delay/2`).
3. Tests with `tmp_path` for every error case.
4. Reach 100% line coverage for `models.py`, `evaluate.py` and `config.py`, then try `--cov-branch`.

<details><summary>Hint 1</summary>`MonitorConfig.model_validate_json(path.read_text(encoding="utf-8"))` (Day 23).</details>
<details><summary>Hint 2</summary>Catch `FileNotFoundError` and `ValidationError` separately to make the messages specific.</details>
<details><summary>Hint 3</summary>For the error message, the first error's `loc` and `msg` are usually enough.</details>

### Expert stretch goals (optional)
1. Add "flapping" detection: a site that changed between ok and failed more than 4 times in the last 10 checks gets a warning flag.
2. Add `[tool.coverage.report] fail_under = 100` scoped to the domain files.
3. Write one property-based test with `hypothesis`: `uptime_pct` is always between 0 and 100.

---

## Self-check (tick honestly before saying "done")
- [ ] I can explain why the domain code has no I/O.
- [ ] My models validate every rule, and the tests prove it.
- [ ] `evaluate` implements the 4 status rules, tested one by one.
- [ ] `run_checks` works with fakes through the protocols.
- [ ] I can read a coverage report and close the gaps.
- [ ] Drill 1 done. (Drills 2–3 are a bonus, but tomorrow builds on Drill 2.)

**Next:** [Day 31: Mini-project B, uptime monitor: integration](day-31-uptime-integration.md)
