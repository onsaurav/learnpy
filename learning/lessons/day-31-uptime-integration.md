# Day 31: Mini-Project B: Uptime Monitor, Part 2 (Integration) & 30-Day Review

**Time:** 3 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Drill 1 (the HTTP checker) |
| 2 | Level 2 and Drill 2 (SQLite history) |
| 3 | Level 3, Drill 3 (CLI + Rich), the quality gate and the review |

**Today you will:**
- Connect yesterday's pure domain to the real world: HTTP, a database, a CLI.
- Use SQLite, the database built into Python.
- Run the finished tool end to end, with `mypy --strict` and `ruff` clean.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–30, answer before opening)
1. Which httpx exceptions mean "the server was too slow" and "couldn't connect"?
2. How do you test an httpx client without the internet?
3. What's the difference between a Typer argument and an option?
4. What does `CliRunner().invoke(app, [...])` return?
5. In the uptime project, which modules must never do I/O?

<details><summary>Answers</summary>

1. `httpx.TimeoutException` and `httpx.ConnectError` (both are `RequestError`s).
2. `httpx.Client(transport=httpx.MockTransport(handler))`.
3. An argument is positional and usually required. An option is named (`--x`) and has a default.
4. A result with `.exit_code`, `.output` and `.exception`.
5. `models.py` and `evaluate.py`.
</details>

---

## Level 1: Beginner: the real checker

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Adapter** | Code that connects your domain to one outside technology (HTTP, SQLite). It implements a protocol. |
| **SQLite** | A small database stored in one file. Built into Python as `sqlite3`. |
| **SQL** | The language for databases: `CREATE TABLE`, `INSERT`, `SELECT`. |
| **Parameterised query** | SQL with `?` placeholders, values passed separately. Safe against SQL injection. |
| **Composition root** | The one place that builds the real objects and wires them together (here: the CLI). |

### `HttpChecker`: an adapter for the `Checker` protocol
```python
class HttpChecker:
    def __init__(self, http: httpx.Client, clock: Callable[[], datetime]) -> None: ...
    def check(self, site: Site) -> CheckResult: ...
```
What `check` does, in words:
1. Note the time, send `GET` to the site with **its** timeout.
2. Measure the latency with `time.perf_counter()` before and after (more precise than `datetime`).
3. Success = the status code equals `site.expected_status`.
4. A timeout or connection error is **not a crash**: it's a failed `CheckResult` with `error` filled in.

> 🧠 An adapter turns outside problems (exceptions, odd formats) into domain values. The domain never sees `httpx`.

---

## Level 2: Intermediate: SQLite in 10 minutes

### Step 1: Connect and create a table (in the REPL)
```python
import sqlite3

con = sqlite3.connect(":memory:")       # a database in memory; use a file path for a real one
con.execute("""
    CREATE TABLE IF NOT EXISTS checks (
        id INTEGER PRIMARY KEY,
        url TEXT NOT NULL,
        checked_at TEXT NOT NULL,
        ok INTEGER NOT NULL,
        status_code INTEGER,
        latency_ms REAL,
        error TEXT
    )
""")
```

### Step 2: Insert with placeholders
```python
con.execute(
    "INSERT INTO checks (url, checked_at, ok, latency_ms) VALUES (?, ?, ?, ?)",
    ("https://a.com/", "2026-12-30T10:00:00+00:00", 1, 120.5),
)
con.commit()
```
> ⚠️ **Never** build SQL with f-strings: `f"... WHERE url = '{url}'"`. A URL containing `'` breaks it, and a
> malicious value can run its own SQL (SQL injection). Always use `?` and pass a tuple.

### Step 3: Read rows
```python
con.row_factory = sqlite3.Row
rows = con.execute(
    "SELECT * FROM checks WHERE url = ? ORDER BY checked_at DESC LIMIT ?", ("https://a.com/", 50)
).fetchall()
rows[0]["latency_ms"]       # 120.5: columns by name thanks to sqlite3.Row
```

### Step 4: Transactions with `with`
```python
with con:                   # commits at the end, rolls back if an error happens inside
    con.execute("INSERT ...", (...))
```
The `with con:` block is a transaction (Day 13). It does **not** close the connection; call `con.close()` for that.

### Types between Python and SQLite
| Python | SQLite column | Convert |
|---|---|---|
| `str` | `TEXT` | as is |
| `int` / `bool` | `INTEGER` | `bool` → `int(ok)`, back with `bool(row["ok"])` |
| `float` | `REAL` | as is |
| `datetime` | `TEXT` | `.isoformat()` / `datetime.fromisoformat(...)` |
| `None` | `NULL` | as is |

ISO timestamps sort correctly as text, so `ORDER BY checked_at` works.

---

## Level 3: Advanced: the CLI and the wiring

### Commands
| Command | Does |
|---|---|
| `check [--config sites.json] [--db uptime.db]` | runs one round of checks, stores results, prints the report table |
| `report [--db ...] [--last 50]` | prints the report from stored history only, no new checks |
| `history URL [--limit 10]` | prints the last checks for one site |
| `watch [--every 60] [--rounds N]` | runs `check` repeatedly (Ctrl+C stops it cleanly) |

### The composition root
Only `cli.py` creates real objects:
```python
with httpx.Client(follow_redirects=True) as http:
    checker = HttpChecker(http, clock=lambda: datetime.now(UTC))
    store = SqliteHistory(db_path)
    reports = run_checks(config, checker, store)      # from Day 30, unchanged!
```
`run_checks` from Day 30 works with the real objects without a single change. That's the payoff of protocols.

### The Rich report table
Colour the status: green `UP`, yellow `DEGRADED`, red `DOWN`, dim `UNKNOWN`. A `dict[Status, str]` mapping status to a Rich style keeps it short.

### Exit codes for scripts
`check` exits with **1** if any site is `DOWN`. Then a scheduled task or CI job can react to it.

### Run it
```powershell
cd practice/uptime
uv run python -m uptime check --config sites.json --db uptime.db
uv run python -m uptime report --db uptime.db
```

---

## Level 4: Expert: professional notes
- **Adapters are tested two ways:** with fakes at their boundary (`MockTransport`, `:memory:` SQLite) for speed, and once
  for real, by hand or in a slow test marked `@pytest.mark.slow`.
- **Ctrl+C** raises `KeyboardInterrupt`. Catch it in `watch` only, print a summary, and exit 0.
- **SQLite and threads:** a connection belongs to the thread that created it. Fine here; matters later with async (Day 39).
- **Schema changes:** with SQLite and `CREATE TABLE IF NOT EXISTS`, adding a column later needs a migration. Day 38 (Alembic) solves this properly.
- **Indexes:** `CREATE INDEX IF NOT EXISTS idx_checks_url_time ON checks(url, checked_at)` makes "last N for a URL" fast as history grows.
- **The 30-day checkpoint:** you now have models, protocols, pure logic, adapters, a CLI, tests, typing and linting. That's the
  structure of most real Python services. Phase 3 adds concurrency and a web API on top of the same ideas.

---

## Pitfalls
- **Forgetting `con.commit()`** (or `with con:`) → data disappears when the program ends.
- **Measuring latency with `datetime.now()`** → affected by clock changes. Use `time.perf_counter()`.
- **Catching `Exception` in the checker** hides bugs. Catch `httpx.HTTPError`.
- **Different URL spellings** (`https://a.com` vs `https://a.com/`) creating two histories. Always store `str(site.url)`.
- **Long checks blocking `watch`**: each round takes as long as the slowest site. Day 32–33 fix this with async.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| SQLite | `con = sqlite3.connect(path)` · `con.execute(sql, params)` · `con.row_factory = sqlite3.Row` |
| Safe SQL | `"... WHERE url = ?"` + `(url,)` · never f-strings |
| Transactions | `with con:` commits or rolls back · `con.close()` |
| Timing | `start = time.perf_counter()` … `(time.perf_counter() - start) * 1000` |
| Adapter | implements a protocol, converts outside errors into domain values |
| Wiring | only the CLI creates real objects (composition root) |
| Gate | `ruff format --check` · `ruff check` · `mypy --strict` · `pytest --cov` |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. What does `sqlite3.sqlite_version` show?
2. What does `con.execute("SELECT 1 + 1").fetchone()` return?
3. What happens if you insert `NULL` into a `NOT NULL` column?
4. What does `cursor.lastrowid` give after an `INSERT`?
5. What is the difference between `fetchone()`, `fetchall()` and looping over the cursor?

<details><summary>Answers</summary>

1. The version of the SQLite library inside Python.
2. `(2,)`, a tuple (or a `Row` with `row_factory` set).
3. `sqlite3.IntegrityError: NOT NULL constraint failed: checks.url`.
4. The id of the row just inserted.
5. One row (or `None`), all rows as a list, or one row at a time, lazily (Day 12).
</details>

---

## Drills (write every line yourself, no copy-paste)

Everything goes in `practice/uptime/`. All the logic is yours.

### Drill 1: Beginner: `uptime/checker.py` + `tests/test_checker.py`
**Goal:** a real HTTP checker that never crashes.

`HttpChecker` as described in Level 1. Tests with `MockTransport`:
- 200 → ok with a latency;
- 503 when 200 is expected → not ok, status code stored;
- a handler raising `httpx.ConnectTimeout` → not ok, `error` mentions the timeout, latency `None`;
- the request used the site's timeout (check `request.extensions["timeout"]`).

<details><summary>Hint 1</summary>`client.get(str(site.url), timeout=site.timeout_s)`.</details>
<details><summary>Hint 2</summary>Wrap only the request in `try`. Build the `CheckResult` in each branch.</details>
<details><summary>Hint 3</summary>A fixed clock (`lambda: datetime(2026, 12, 30, tzinfo=UTC)`) makes `checked_at` testable.</details>

### Drill 2: Intermediate: `uptime/storage.py` + `tests/test_storage.py`
**Goal:** a SQLite `HistoryStore`.

`SqliteHistory(path: Path | str)` creates the table and index if needed, with `add(result)` and `recent(url, limit)`
(newest **last**, to match Day 30's rule). Plus `urls() -> list[str]` and `close()`.
Tests with `tmp_path` (and one with `":memory:"`): round-trip of every field including `None`s and the timezone,
the order and the limit, data surviving a new `SqliteHistory` on the same file.

<details><summary>Hint 1</summary>Select `ORDER BY checked_at DESC LIMIT ?`, then reverse the list in Python.</details>
<details><summary>Hint 2</summary>Convert each row back with `CheckResult(...)`, turning `ok` into a bool and the text into a datetime.</details>
<details><summary>Hint 3</summary>Make `SqliteHistory` a context manager (`__enter__`/`__exit__`, Day 13) so tests close it cleanly.</details>

### Drill 3: Advanced: `uptime/cli.py` + `uptime/__main__.py` + `tests/test_cli.py`
**Goal:** the finished tool, and a full quality gate.

1. The four commands from Level 3, with a coloured Rich table and the exit code rule.
2. CLI tests with `CliRunner`: inject a fake checker. (Hint: a module-level factory function the tests can `monkeypatch`.)
3. Run it for real against your `sites.json`, at least 5 rounds with `watch --every 5 --rounds 5`.
4. Quality gate for `practice/uptime`: `ruff format --check`, `ruff check`, `mypy --strict`, `pytest --cov` all clean.

<details><summary>Hint 1</summary>`__main__.py` only needs `from uptime.cli import app` and `app()`.</details>
<details><summary>Hint 2</summary>`def make_checker(http) -> Checker:` in `cli.py`. Tests replace it with `monkeypatch.setattr(cli, "make_checker", ...)`.</details>
<details><summary>Hint 3</summary>`watch` can take an injectable `sleep` function, so the test doesn't actually wait.</details>

### Expert stretch goals (optional)
1. Add `report --json` output and a `--since 2h` option parsed with a regex (Day 10).
2. Measure how long one `check` round takes with 10 sites. Write the number down: Day 32 will beat it.
3. Add a `prune --keep-days 30` command that deletes old rows in one SQL statement.

---

## 30-day review (10 min, after the drills)
Write down, in a comment at the top of `uptime/cli.py` or in a note:
1. Three things you can now write **without looking anything up**.
2. Three things you still look up every time. Tell your AI tutor: they become Weak Spots.
3. One thing in this project you'd design differently now.

---

## Self-check (tick honestly before saying "done")
- [ ] My checker turns every network problem into a failed `CheckResult`.
- [ ] I can create a table, insert with `?` and read rows with `sqlite3` **without looking at this page**.
- [ ] The CLI is the only place that creates real objects.
- [ ] The tool works end to end on real sites.
- [ ] `mypy --strict`, `ruff` and `pytest --cov` are clean.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 32: asyncio and the event loop](day-32-asyncio-basics.md)
