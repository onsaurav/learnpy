# Day 29: Automated Linting & Idiom Enforcement with Ruff

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2, Drill 1 |
| 2 | Level 3, Drill 2, then Drill 3 if time allows |

**Today you will:**
- Format all your code the same way with one command.
- Let Ruff point out non-idiomatic code, and learn the better form from each message.
- Configure the rules once in `pyproject.toml`, for the whole project.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–28, answer before opening)
1. Why should a log call use `"%s"` placeholders instead of an f-string?
2. What does `pathlib` replace (Day 09)?
3. What is the mutable default trap?
4. What is the idiomatic way to loop with an index?
5. Which `mypy` setting turns on every strict check?

<details><summary>Answers</summary>

1. The text is only built if the message is actually shown.
2. String path handling with `os.path` and manual `/` or `\\` joining.
3. A default like `items=[]` is created once and shared between calls.
4. `for i, item in enumerate(items):`
5. `strict = true` (or `--strict`).
</details>

---

## Level 1: Beginner: format and check

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Linter** | A tool that reads code and points out bugs, bad style and outdated idioms. |
| **Formatter** | A tool that rewrites code layout (spaces, quotes, line breaks) to one standard style. |
| **Rule** | One check, with a code like `F401` (unused import). |
| **Rule set** | A family of rules with a common prefix, like `B` (bugbear) or `UP` (pyupgrade). |
| **Autofix** | A change the tool can make for you. |

Ruff does both jobs (lint + format), and it's very fast. It's already a dev dependency (Day 01).

### Step 1: Format
```powershell
uv run ruff format practice/day17
```
✅ `N files reformatted, M files left unchanged`. Open a file: spacing and quotes are now consistent.

`uv run ruff format --check .` only **reports** what would change. That's what CI uses.

> 🧠 The formatter ends all style arguments. Don't format by hand; run it before every commit.

### Step 2: Lint
```powershell
uv run ruff check practice/day17
```
Each finding looks like:
```
practice\day17\shapes.py:3:8: F401 [*] `os` imported but unused
```
Read it as **file : line : column : rule code : message**. `[*]` means Ruff can fix it automatically.

### Step 3: Fix automatically
```powershell
uv run ruff check --fix practice/day17
```
Safe fixes are applied. Then read the remaining findings and fix them yourself.

### Step 4: Ask Ruff what a rule means
```powershell
uv run ruff rule F401
```
Prints the explanation, **why** it matters and an example. This is your offline documentation (5-minute rule).

---

## Level 2: Intermediate: configure the rules

### The default rules are minimal
By default Ruff only checks `E` (some style errors) and `F` (Pyflakes: real mistakes). The learning value is in the
extra rule sets. Add this to the **root** `pyproject.toml`:
```toml
[tool.ruff]
line-length = 100
target-version = "py313"

[tool.ruff.lint]
select = [
    "E", "W",   # pycodestyle: style errors and warnings
    "F",        # pyflakes: unused names, undefined names
    "I",        # isort: import order
    "UP",       # pyupgrade: use modern Python syntax
    "B",        # bugbear: likely bugs (mutable defaults, ...)
    "SIM",      # simplify: shorter, clearer constructs
    "C4",       # comprehensions: better list/dict/set building
    "PTH",      # use pathlib instead of os.path
    "RUF",      # Ruff's own rules
    "N",        # pep8 naming
    "G",        # logging format
]
```
Run `uv run ruff check practice` again. Expect many findings in older drills. That's the point.

### The rule sets that teach the most
| Code | Example of what it catches | The idiom it teaches |
|---|---|---|
| `UP006` | `List[str]` | use `list[str]` (Day 20) |
| `UP045` | `Optional[str]` | use `str \| None` |
| `B006` | `def f(items=[])` | use `None` and create inside (Day 07) |
| `B904` | `raise X` inside `except` without `from` | `raise X from err` (Day 08) |
| `SIM108` | 4-line `if`/`else` assigning one variable | `x = a if cond else b` |
| `SIM118` | `key in d.keys()` | `key in d` (Day 04) |
| `C401`, `C416` | `set([x for x in y])`, `[x for x in y]` | `{x for x in y}`, `list(y)` (Day 06) |
| `PTH123` | `open(path)` | `Path(path).open()` (Day 09) |
| `RUF005` | `[1] + other_list` | `[1, *other_list]` |
| `G004` | `logger.info(f"...")` | `logger.info("... %s", x)` (Day 26) |
| `I001` | unsorted imports | stdlib, third-party, local, each sorted |
| `E741` | a variable called `l` or `O` | readable names |

### Ignoring a rule
| Where | How |
|---|---|
| One line | `x = eval(text)  # noqa: S307` — always with the code |
| One file / folder | `[tool.ruff.lint.per-file-ignores]` `"tests/*" = ["S101"]` |
| Everywhere | `ignore = ["E501"]` in `[tool.ruff.lint]` |

> 🧠 Every ignore needs a reason. "The linter is annoying" isn't one. Usually the rule is teaching you something.

---

## Level 3: Advanced: a real quality setup

### Ruff + mypy + pytest together
Add mypy's settings next to Ruff's, so everyone runs the same checks:
```toml
[tool.mypy]
strict = true

[tool.pytest.ini_options]
addopts = "-ra"
```
Then one sequence checks everything:
```powershell
uv run ruff format --check . ; uv run ruff check . ; uv run mypy src practice/day20 ; uv run pytest
```
In PowerShell, `;` runs commands one after another. A short script (`check.ps1`) saves typing.

### Excluding folders
```toml
[tool.ruff]
extend-exclude = ["learning", "doc"]
```
`.venv` and other common folders are excluded by default.

### VS Code integration
Install the **Ruff** extension (by Astral). Then in `.vscode/settings.json`:
```json
"[python]": {
    "editor.defaultFormatter": "charliermarsh.ruff",
    "editor.formatOnSave": true,
    "editor.codeActionsOnSave": { "source.fixAll.ruff": "explicit", "source.organizeImports.ruff": "explicit" }
}
```
Now every save formats and fixes. You'll still see the remaining problems as squiggles.

### Reading unfamiliar findings
When a rule surprises you:
1. `uv run ruff rule <CODE>` and read the "Why is this bad?" section.
2. Fix it by hand once, even if `--fix` could do it. That's how the idiom moves into your fingers.
3. Note it in a findings file (Drill 2). Patterns you see 3 times become Weak Spots.

---

## Level 4: Expert: professional notes
- **`--unsafe-fixes`** applies fixes that might change behaviour. Review the diff before keeping them.
- **`select = ["ALL"]`** turns on everything, including very opinionated rules. Some teams start there and `ignore` what they disagree with.
  For learning, a curated list (above) is better.
- **`ruff check --statistics`** counts findings per rule: a good way to see your most common habits.
- **pre-commit hooks** run Ruff automatically before each `git commit`, so bad code never gets committed.
- **CI** (GitHub Actions etc.) runs `ruff format --check`, `ruff check`, `mypy` and `pytest` on every push.
- **Ruff replaces** flake8, isort, pyupgrade, black and many plugins, with one fast tool and one config.
- **Docstring rules (`D`)** and **annotation rules (`ANN`)** are useful for libraries. mypy `--strict` already forces annotations.

---

## Pitfalls
- **Putting rules under `[tool.ruff]` instead of `[tool.ruff.lint]`** → old style, with a deprecation warning.
- **Blind `--fix`** without reading what changed. Look at `git diff`.
- **`# noqa` without a code** silences **every** rule on that line. Always write `# noqa: CODE`.
- **Formatter vs line length:** the formatter keeps lines short where it can. Very long strings may still exceed it (E501).
- **Fighting the formatter** by hand-aligning things. It will undo it. Let it win.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Format | `uv run ruff format .` · `--check` for CI |
| Lint | `uv run ruff check .` · `--fix` · `--statistics` |
| Explain | `uv run ruff rule B006` |
| Config | `[tool.ruff]` (line-length, target) · `[tool.ruff.lint] select = [...]` |
| Teaching sets | `UP` `B` `SIM` `C4` `PTH` `RUF` `I` `G` `N` |
| Ignore | `# noqa: CODE` · `per-file-ignores` · `ignore = [...]` |
| All checks | `ruff format --check` → `ruff check` → `mypy` → `pytest` |

---

## REPL explorations (use only the terminal and `ruff rule`)
1. What does `uv run ruff rule SIM108` say is bad, and what's the fix?
2. What does `uv run ruff linter` list?
3. What does `uv run ruff check --show-settings practice | Select-String line-length` show?
4. Which rule flags `except:` without a type? (Try it, then `ruff rule` it.)
5. What does `uv run ruff check --statistics practice` say is your most common finding?

<details><summary>Answers</summary>

1. An `if`/`else` block that only assigns one variable. Use a conditional expression (ternary).
2. Every rule set, with its prefix.
3. The line length Ruff actually uses for that folder.
4. `E722` (bare except).
5. Your answer. Write it down: it's a real weak spot.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/day29/`. All the logic is yours.

### Drill 1: Beginner: `practice/day29/messy.py`
**Goal:** let Ruff teach you, one finding at a time.

1. Add the `[tool.ruff]` and `[tool.ruff.lint]` settings above to the root `pyproject.toml`.
2. Type this deliberately bad code into `messy.py` (it's the **input**):
```python
import os, sys
from typing import List, Optional
import json

def load(path, items=[]):
    f = open(os.path.join(path, "data.json"))
    data = json.loads(f.read())
    for i in range(len(data)):
        if data[i]["active"] == True:
            items.append(data[i]["name"])
    return items

def describe(user: Optional[dict]) -> str:
    if user is None:
        result = "nobody"
    else:
        result = user["name"]
    return result

def names(rows: List[dict]) -> list:
    return list([r["name"] for r in rows if "name" in r.keys()])

try:
    load(".")
except:
    pass
```
3. Run `uv run ruff check practice/day29/messy.py`. For **each** finding: run `ruff rule <code>`, then fix it **by hand**.
4. Done when `ruff check` and `ruff format --check` are both clean. The code should still do the same thing.

<details><summary>Hint 1</summary>Start with the imports (`F401`, `E401`, `UP035`, `I001`). They're the easiest.</details>
<details><summary>Hint 2</summary>`B006` (mutable default), `SIM115` (open without `with`) and `PTH` (open/os.path) need you to change how the function works a little. You should see about 16 findings in total.</details>
<details><summary>Hint 3</summary>`E712` (`== True`) and `SIM108` (the `if`/`else`) each have a one-line idiomatic form.</details>

### Drill 2: Intermediate: `practice/day29/FINDINGS.md`
**Goal:** find your own habits.

1. Run `uv run ruff check --statistics practice` over all your drills (Days 01–28).
2. In `FINDINGS.md`, list your top 5 rules, with for each: the code, one example from your code, and the better idiom in your own words.
3. Fix all findings in **two** earlier days of your choice by hand.
4. Tell your AI tutor the top 3, so they go into Weak Spots.

<details><summary>Hint 1</summary>`--statistics` sorts by count. Use `ruff check practice/dayNN` to look at one day at a time.</details>
<details><summary>Hint 2</summary>Some findings are style, some are real bugs (`B`, `F`). Fix the bugs first.</details>
<details><summary>Hint 3</summary>A Markdown table keeps `FINDINGS.md` readable.</details>

### Drill 3: Advanced: a full quality gate
**Goal:** one command that checks everything.

1. Add `[tool.mypy] strict = true` and `[tool.pytest.ini_options]` to `pyproject.toml`. Exclude `learning` and `doc` from Ruff.
2. Write `practice/day29/check.ps1` that runs `ruff format --check`, `ruff check`, `mypy` on `src` and Days 20–28, and `pytest` on Days 24–28,
   stopping at the first failure (`if ($LASTEXITCODE -ne 0) { exit 1 }` after each).
3. Set up VS Code format-on-save with Ruff.
4. Make the whole gate pass.

<details><summary>Hint 1</summary>Run it with `powershell -File practice/day29/check.ps1`.</details>
<details><summary>Hint 2</summary>mypy may complain about libraries without type information. `ignore_missing_imports = true` is a pragmatic fix for those modules only.</details>
<details><summary>Hint 3</summary>Duplicate test file names across days break pytest when run together (Day 24). Rename one if you see `import file mismatch`.</details>

### Expert stretch goals (optional)
1. Try `select = ["ALL"]` on one drill folder. Read 10 findings you've never seen and decide: adopt or ignore, with a reason.
2. Set up `pre-commit` with the Ruff hooks so `git commit` runs them.
3. Write a GitHub Actions workflow file (no need to push) that runs your `check.ps1` steps on Ubuntu.

---

## Self-check (tick honestly before saying "done")
- [ ] I can format, lint, fix and explain a rule with Ruff **without looking at this page**.
- [ ] I know what `UP`, `B`, `SIM` and `C4` teach.
- [ ] I configured Ruff and mypy in `pyproject.toml`.
- [ ] I fixed findings by hand and wrote down my top habits.
- [ ] I can run all quality checks with one command.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 30: Mini-project A, uptime monitor: domain](day-30-uptime-domain.md)
