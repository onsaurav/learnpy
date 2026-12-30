# Day 58: Capstone Quality Audit

**Time:** 2–3 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 (`mypy --strict`), Drill 1 |
| 2 | Level 2 (Ruff, coverage), Drill 2 |
| 3 | Level 3 and 4 (review checklist, CI), Drill 3 |

**Today you will:**
- Make the capstone pass `mypy --strict`, a strict Ruff rule set and a coverage gate.
- Review your own code like a senior reviewer, with a checklist.
- Run every check with one command, locally and in CI.

> Build day: you know every tool already. Today is about being thorough.

---

## Warm-up (5 min, from Days 01–57, answer before opening)
1. What does `mypy --strict` turn on, in short?
2. What's the difference between `ruff check` and `ruff format`?
3. What's a `# type: ignore[code]` for, and why the `[code]`?
4. What does `--cov-fail-under=85` do?
5. Name 3 things a security review of an API checks.

<details><summary>Answers</summary>

1. Many checks: every function must be typed, no implicit `Any`, no untyped calls, warnings on unused ignores, and more.
2. `check` finds problems (lint rules); `format` rewrites the layout (like Black).
3. Silencing one specific mypy error on one line. The code makes sure you don't silence other errors by accident.
4. Makes pytest fail if total coverage is below 85%.
5. Any of: authentication on every route, authorisation (owner checks), input validation, secrets out of code, no internal details in errors, rate limits, SSRF on outbound URLs.
</details>

---

## Level 1: Beginner: `mypy --strict`

### Step 1: Run it and count
```powershell
cd practice/capstone
uv run mypy --strict src tests
```
✅ A list of `file:line: error: ... [code]` lines and a total. Write the total in `AUDIT.md` as the "before" number.

### Step 2: Fix in this order
| Error code | Usual fix |
|---|---|
| `no-untyped-def` | add parameter and return types (`-> None` too) |
| `type-arg` | `dict` → `dict[str, int]`, `list` → `list[Task]` |
| `no-any-return` | the value came from something untyped (often JSON): validate it into a model, or `cast` with a comment |
| `union-attr` | `x` may be `None`: check `if x is None:` first |
| `arg-type` | the value's type doesn't match: fix the value or the signature |
| `import-untyped` | a library without types: install its stubs (`types-...`) or configure an override for that module only |

### Step 3: `Any` and `cast` are a last resort
Each `cast(...)` or `# type: ignore[...]` gets a comment saying **why**. Count them in `AUDIT.md`. Fewer is better.

> 🧠 Strict typing in a FastAPI + SQLAlchemy + Pydantic app is very achievable: all three ship type information. If something is hard to type, it's often a design smell.

---

## Level 2: Intermediate: Ruff and coverage

### A stricter Ruff rule set
In `pyproject.toml`, extend your Day 29 selection, for example: `E`, `F`, `W`, `I`, `UP`, `B`, `SIM`, `C4`, `PTH`, `RUF`, `N` (naming), `S` (security, from Bandit),
`ASYNC` (async mistakes), `PL` (Pylint rules), `T20` (leftover `print`), `ERA` (commented-out code), `DTZ` (naive datetimes).
```powershell
uv run ruff check . --statistics
```
✅ A count per rule. Fix by hand, rule by rule (`ruff rule S105` explains each). Use `--fix` only for safe, mechanical rules (`I`, `UP`).

Some rules don't fit tests (e.g. `S101` "assert used"). Turn them off **for tests only**:
```toml
[tool.ruff.lint.per-file-ignores]
"tests/**" = ["S101"]
```

### Coverage that means something
```powershell
uv run pytest --cov=taskhook --cov-branch --cov-report=term-missing
```
`--cov-branch` also checks that both sides of every `if` ran. Look at **what** is missing, not only the percentage: an untested `raise` in a service matters; an untested `if __name__ == "__main__":` doesn't.

---

## Level 3: Advanced: the review checklist

Read your own code, file by file, with these questions. Note every finding in `AUDIT.md` (file, line, issue, fix, done?).

| Area | Questions |
|---|---|
| **Correctness** | Every rule tested? Edge cases (empty lists, `None`, duplicates, time zones)? |
| **Security** | Every route authenticated? Every query filtered by owner? Secrets only in settings? Webhook URLs checked? Errors leak nothing? |
| **Async** | Any blocking call in `async def` (`time.sleep`, file I/O in hot paths, sync HTTP)? Tasks kept and cancelled on shutdown? |
| **Database** | N+1 queries (turn on `echo` and look)? Indexes for the filters you use? Transactions: one per request? |
| **Errors** | One error shape? Right status codes? Logged with request ID? |
| **Naming** | Do names say what things are? Any `data`, `info`, `tmp`, `x` left? |
| **Simplicity** | Dead code? Functions over ~40 lines? Copy-pasted blocks? Abstractions used only once? |
| **Docs** | Docstrings on public functions? `/docs` complete? `ARCHITECTURE.md` matches the code? |

### Dependency hygiene
```powershell
uv tree --outdated
uvx pip-audit
```
`pip-audit` checks your dependencies against known vulnerabilities. Update what's flagged, then rerun the tests.

---

## Level 4: Expert: one command, and CI

### One local command
A `scripts/check.ps1` (or `tasks.ps1`) that stops at the first failure:
```
uv run ruff format --check .
uv run ruff check .
uv run mypy --strict src tests
uv run pytest --cov=taskhook --cov-branch --cov-fail-under=85
uv run alembic check
```

### CI with GitHub Actions
`.github/workflows/ci.yml` at the **repository root** (GitHub only reads it there). In words:
- trigger on push and pull request;
- one job on `ubuntu-latest`: checkout, install uv (`astral-sh/setup-uv`), `uv sync --locked` in `practice/capstone`, then the same five commands;
- optional: a PostgreSQL service and running the tests against it.

### Professional notes
- **Fix the cause, not the warning.** Silencing is a decision you write down.
- **Ratchet:** if you can't fix everything today, make CI fail on **new** problems only (a baseline), and lower the baseline over time.
- **Pre-commit hooks** run fast checks (format, lint) before each commit; CI runs everything.
- **Review in small batches.** One area at a time catches more than one long read.

---

## Pitfalls
- **Blanket `# type: ignore`** without a code → hides future errors on that line.
- **`--fix` with unsafe rules** → behaviour changes you didn't review.
- **Chasing 100% coverage** with tests that assert nothing → numbers without confidence.
- **Ignoring rules project-wide** because a few lines trigger them → use `per-file-ignores` or a line-level `noqa` with a reason.
- **CI that differs from local** → "works on my machine". Same commands, same lock file.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Types | `mypy --strict src tests` · fix `no-untyped-def` first · `ignore[code]` + reason |
| Lint | `ruff check . --statistics` · `ruff rule CODE` · `per-file-ignores` for tests |
| Format | `ruff format --check .` |
| Coverage | `--cov-branch --cov-report=term-missing --cov-fail-under=85` |
| Deps | `uv tree --outdated` · `uvx pip-audit` |
| Migrations | `alembic check` |
| CI | `.github/workflows/ci.yml` at repo root · `astral-sh/setup-uv` · `uv sync --locked` |

---

## REPL explorations (use the terminal)
1. `uv run mypy --strict --show-error-codes src | Select-Object -Last 1`: your total before and after?
2. `uv run ruff check . --statistics`: the top 3 rules?
3. `uv run ruff rule S105`: what does it catch?
4. What does `uv run mypy --strict --warn-unused-ignores src` report about your ignores?
5. `uvx pip-audit`: any findings?

<details><summary>Answers</summary>

1. Your numbers. The goal for "after" is 0.
2. Your numbers; often `UP`, `B` and `PL` rules in older code.
3. Hard-coded password strings (a variable named like `password = "..."`).
4. Ignores that no longer silence anything; delete them. (`--strict` already includes this warning.)
5. Your result. No findings is the goal.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/capstone/`.

### Drill 1: Beginner: `mypy --strict` to zero
- Before/after counts in `AUDIT.md`, plus a list of every `cast` and `type: ignore` with its reason.

<details><summary>Hint 1</summary>Start with `tests/`: fixtures need return types too (`AsyncIterator[httpx.AsyncClient]`).</details>
<details><summary>Hint 2</summary>For JSON columns, `Mapped[dict[str, Any]]` is honest; validate into a Pydantic model where you read it.</details>
<details><summary>Hint 3</summary>`reveal_type(x)` in code makes mypy print what it thinks `x` is. Remove it afterwards.</details>

### Drill 2: Intermediate: strict Ruff + branch coverage
- The extended rule set, all findings fixed or explained, test-only ignores in `per-file-ignores`.
- Branch coverage ≥ 85%, and every service `raise` covered. Numbers in `AUDIT.md`.

<details><summary>Hint 1</summary>Fix one rule family per commit. It keeps the review readable.</details>
<details><summary>Hint 2</summary>`DTZ` findings: use `datetime.now(UTC)`.</details>
<details><summary>Hint 3</summary>`ERA` (commented-out code): delete it. Git remembers.</details>

### Drill 3: Advanced: the review and CI
- The Level 3 checklist applied to every file in `src/`, findings in `AUDIT.md`, all fixed or ticketed (a "later" list with reasons).
- `scripts/check.ps1` with the five commands, and `.github/workflows/ci.yml` at the repo root running them for `practice/capstone`.
- `uvx pip-audit` clean.

<details><summary>Hint 1</summary>In the workflow, `defaults: run: working-directory: practice/capstone`.</details>
<details><summary>Hint 2</summary>`$ErrorActionPreference = "Stop"` doesn't stop on native command failures in Windows PowerShell 5.1; check `$LASTEXITCODE` after each command and `exit` if it's not 0.</details>
<details><summary>Hint 3</summary>Push to a branch and open the Actions tab to see the run.</details>

### Expert stretch goals (optional)
1. Add `pre-commit` with Ruff and mypy hooks.
2. Add a nightly CI job that runs the integration tests against PostgreSQL.
3. Try `uvx pyright --outputjson src` (strict mode) and compare its findings with mypy.

---

## Self-check (tick honestly before saying "done")
- [ ] `mypy --strict` is clean, and every ignore has a reason.
- [ ] Strict Ruff is clean, with only justified ignores.
- [ ] Branch coverage ≥ 85%, with every user-facing error path tested.
- [ ] `AUDIT.md` lists the review findings and what I did.
- [ ] One command runs all checks; CI runs the same.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 59: Packaging, README and one-command setup](day-59-packaging-readme.md)
