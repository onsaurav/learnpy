# Day 01 — Project Setup, uv, Virtual Environments & REPL Inspection

**Phase:** 1 · **Time:** 45–60 min
**Mental model:** every project is an isolated interpreter + its own `site-packages`, described
by `pyproject.toml` and pinned by `uv.lock`. The REPL is your documentation browser.

---

## 1. Warm-up recall (baseline — no lookup, 5 min)
First day, so this is a baseline check of what you already know. Answer in your head, then expand.

1. What does `[1, 2, 3][::-1]` return?
2. What's the difference between `"a,b".split(",")` and `"a,b".partition(",")`?
3. What is printed by `print(type(None))`?
4. Which is falsy: `"0"`, `0`, `[0]`, `{}`?

<details><summary>Answers</summary>

1. `[3, 2, 1]`
2. `['a', 'b']` (list, all splits) vs `('a', ',', 'b')` (3-tuple, first separator only, always 3 parts)
3. `<class 'NoneType'>`
4. `0` and `{}`. `"0"` is a non-empty string, and `[0]` is a non-empty list.
</details>

---

## 2. Theory

### 2.1 What a virtual environment actually is
- A venv is a **directory** (`.venv/`) containing:
  - `Scripts/python.exe` (Windows) or `bin/python` (POSIX). This is a lightweight launcher pointing to a
    *base* interpreter.
  - `Lib/site-packages/`, where installed packages go.
  - `pyvenv.cfg`, which records the base interpreter path and version.
- Inside a venv, `sys.prefix` points to the venv and `sys.base_prefix` points to the base install.
  If they are equal, you are **not** in a venv.
- "Activating" only changes `PATH` (and the prompt) for the current shell. With `uv run` you don't
  need to activate at all.

### 2.2 uv: one tool for Python versions, envs, deps, and running
| Command | What it does |
|---|---|
| `uv python list` / `uv python install 3.13` | List / install managed Python versions |
| `uv init` | Create `pyproject.toml`, `.python-version`, `main.py`, `README.md` in the current dir (`uv init name` creates a new dir) |
| `uv add httpx` | Add a runtime dependency → updates `pyproject.toml` + `uv.lock` + installs into `.venv` |
| `uv add --dev pytest ruff` | Add to the `dev` dependency group |
| `uv remove httpx` | Remove a dependency |
| `uv sync` | Make `.venv` exactly match the lockfile (create it if missing) |
| `uv run <cmd>` | Sync if needed, then run `<cmd>` inside the project env: `uv run python app.py`, `uv run pytest` |
| `uv tree` | Show the dependency tree |
| `uv lock --upgrade` | Re-resolve to latest allowed versions |
| `uvx ruff check` | Run a tool in a throwaway env, without adding it to the project |

### 2.3 `pyproject.toml` anatomy (what `uv init` + `uv add` produce)
```toml
[project]
name = "learnpy"
version = "0.1.0"
requires-python = ">=3.13"
dependencies = ["httpx>=0.28"]

[dependency-groups]
dev = ["pytest>=8", "ruff>=0.8"]
```
- `[project]` is the standard (PEP 621) metadata table. `dependencies` = runtime deps.
- `[dependency-groups]` holds dev/test-only deps that are never published.
- Tool configuration lives here too (`[tool.ruff]`, `[tool.mypy]`, `[tool.pytest.ini_options]`).
- **`uv.lock`**: exact resolved versions plus hashes. Commit it. **`.venv/`**: never commit it.

### 2.4 Running code: script vs module
- `python app.py` runs a file, and its directory goes onto `sys.path[0]`.
- `python -m package.module` runs a module by import name, and the **current dir** goes on `sys.path`.
  This is how you run tools (`python -m pytest`, `python -m http.server`, `python -m pydoc str.split`)
  and how you'll run multi-module apps later (Day 15).
- `python -c "..."` runs a one-liner.

### 2.5 The REPL as documentation (Python 3.13 REPL)
| Tool | Use |
|---|---|
| `type(x)` | Exact class of an object |
| `isinstance(x, (int, float))` | Type check that respects inheritance |
| `dir(x)` | All attribute names (including dunders) |
| `help(x)` / `help(str.split)` | Full docstring and signatures. Press `q` to quit the pager |
| `vars(obj)` | An object's `__dict__` (instance attributes) |
| `id(x)` | Identity of the object |
| `x.__doc__` | Docstring only |
| `_` | Result of the last expression (REPL only) |
| `import inspect; inspect.signature(f)` | Just the signature |

3.13 REPL keys: **F1** help browser, **F2** history without prompts, **F3** paste mode,
multi-line editing with arrow keys, `exit` / `quit` work without parentheses.

Reading a method signature in `help()`:
`split(self, /, sep=None, maxsplit=-1)`: parameters before `/` are **positional-only**, and
parameters after `*` are **keyword-only**. You'll write signatures like this on Day 07.

Hiding the dunders: `[n for n in dir(str) if not n.startswith("_")]`

### 2.6 PEP 8 naming (just enough to be consistent from now on)
`snake_case` for functions, variables, modules · `PascalCase` for classes · `UPPER_SNAKE` for
constants · `_leading_underscore` for internal names · 4-space indent · `ruff format` decides the rest.

---

## 3. Pitfalls & gotchas
- **Windows Store `python` alias:** typing `python` can open the Microsoft Store. Disable it under
  *Settings → Apps → Advanced app settings → App execution aliases*, or just always use `uv run`.
- **PowerShell activation blocked:** `.venv\Scripts\Activate.ps1` may need
  `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`. With `uv run` you can skip activation.
- **`pip install` into the global interpreter:** never do this. Always use `uv add` (or `uv pip` inside a venv).
- **IDE using the wrong interpreter:** in VS Code run *Python: Select Interpreter* and pick `.venv`.
  In PyCharm use *Settings → Python Interpreter*. Wrong interpreter → red squiggles and "module not found".
- **Editing `pyproject.toml` deps by hand and forgetting `uv sync`:** with `uv run` this syncs automatically,
  but a bare `python` won't.
- **`.python-version`** pins which Python uv uses for this project. It's separate from `requires-python`,
  which is the constraint for anyone installing the package.

---

## 4. Must-memorize
`uv init` · `uv add` / `uv add --dev` · `uv remove` · `uv sync` · `uv run` · `uvx` · `uv python install`
`type` · `isinstance` · `dir` · `help` · `vars` · `id` · `sys.prefix` vs `sys.base_prefix` · `sys.path`
`python -m module` · positional-only `/` and keyword-only `*` in signatures

---

## 5. REPL explorations (use ONLY `dir`, `help`, and experiments)
Open with `uv run python` once your project exists.

1. How many **public** (non-underscore) methods does `str` have? `list`? `dict`?
2. `str` has three "is it a number?" methods. Find them. Which return `True` for `"²"`? For `"½"`?
3. What does `"  a   b  ".split()` return vs `"  a   b  ".split(" ")`? Why?
4. What does `"www.wow.com".lstrip("w.")` return? Which method does what you probably *wanted*?
5. What does `list.sort()` return? What does `help(sorted)` say it returns?
6. What does `dict.setdefault` return when the key already exists?
7. What happens with `[1, 2, 3].insert(100, "x")`? With `.pop()` on an empty list?
8. In which order does `dict.popitem()` remove items?
9. What is `type(help)`? What is `type(len)`? Why are they different?
10. Inside your project env, print `sys.prefix` and `sys.base_prefix`. Then run `python -c` with the
    same check using your *global* Python (if you have one). Compare.

<details><summary>Answers</summary>

1. Depends on version; in 3.13 roughly: `str` ≈ 47, `list` = 11, `dict` = 11. The exact number matters less than having *seen* them.
2. `isdecimal`, `isdigit`, `isnumeric`. `"²"`: `isdigit` and `isnumeric` are True, `isdecimal` is False. `"½"`: only `isnumeric` is True. For parsing input, `isdecimal` is the strict one.
3. `['a', 'b']`: with no argument it splits on runs of whitespace and drops empty strings. `['', '', 'a', '', '', 'b', '', '']`: an explicit separator splits on every single occurrence.
4. `'ow.com'`. `lstrip` takes a **set of characters**, not a prefix. Use `"www.wow.com".removeprefix("www.")` → `'wow.com'`.
5. `None`. It sorts in place. `sorted()` returns a **new list** and works on any iterable.
6. The existing value. It does not overwrite.
7. Out-of-range `insert` silently appends at the end. `pop()` on empty → `IndexError: pop from empty list`.
8. LIFO: the last inserted key/value pair. Dicts preserve insertion order.
9. `help` is an instance of `_sitebuiltins._Helper` (a callable object added by `site`). `len` is a `builtin_function_or_method`. Not every callable is a function.
10. In the venv they differ (`prefix` = `.venv`). In a global interpreter they are equal.
</details>

---

## 6. Drill — Set up your lab and build a type explorer

### Part A: project setup (15 min)
In `d:\workspace\practice\Python\learnpy`:
1. Install uv (`winget install astral-sh.uv`, or the official PowerShell installer). Verify with `uv --version`.
2. Install Python 3.13 via uv.
3. Turn this folder into a uv project (`uv init` in place). Decide what to do with the generated `main.py` and the existing `app.py`.
4. Add `rich` as a runtime dependency and `pytest` + `ruff` + `mypy` as dev dependencies.
5. Open `pyproject.toml` and `uv.lock` and read them. Find `rich`'s exact locked version and its own dependencies (hint: there's a uv command for the tree).
6. Point your IDE to `.venv` and enable strict type checking (VS Code: `"python.analysis.typeCheckingMode": "strict"`).
7. Create `.gitignore` with at least `.venv/`, `__pycache__/`, `.idea/` if you don't want to commit it. Run `git init` if you want version history (recommended).

### Part B: `practice/day01/explore.py` (25–35 min)
Write a script, from a blank file, that inspects built-in types.

**Requirements**
- Define a function that takes a type (e.g. `str`) and returns a sorted list of its **public** method names.
- For each of `str`, `list`, `dict`, `set`, `tuple`: print the type name and how many public methods it has.
- Print the public methods that `list` and `tuple` **share**, and those that only `list` has.
  (Think about why `tuple` lacks them.)
- Print the **first line** of the docstring of every public `dict` method, formatted as
  `name  →  first doc line`, with names left-aligned in a fixed-width column.
- Run it with `uv run python practice/day01/explore.py`.

**Constraints**
- No Google, no AI. Only `dir()`, `help()`, and tracebacks.
- Use type hints on your function signature.
- Use `if __name__ == "__main__":` for the entry point.

**Sample output shape** (your numbers/text may differ):
```
str     47 public methods
list    11 public methods
...
Shared by list & tuple: count, index
Only list: append, clear, copy, extend, insert, pop, remove, reverse, sort

clear       →  Remove all items from the dict.
copy        →  Return a shallow copy of the dict.
...
```

**Acceptance criteria**
- Runs with no errors via `uv run`.
- `uvx ruff check practice/day01` → no errors.
- Docstring lines with `None` docs don't crash the script.

---

## 7. Stretch goals
1. Accept type names from the command line (`uv run python practice/day01/explore.py str dict`), using `sys.argv`. Print a clear error for unknown names. (Hint: the `builtins` module and `getattr`.)
2. Use `rich` to print the dict-method table as a real `rich.table.Table`. Learn its API **only** through `help(rich.table.Table)`.
3. Also show each method's signature with `inspect.signature`. Note which builtins raise `ValueError` and handle that.

---

## 8. Self-check (tick honestly before saying "done")
- [ ] I can explain what's inside `.venv` and what "activation" actually changes.
- [ ] I know the difference between `pyproject.toml` and `uv.lock`, and which ones get committed.
- [ ] I can add/remove runtime and dev deps and run a script/tool with uv **without looking it up**.
- [ ] I can find any method of a builtin type and read its signature in the REPL, including `/` and `*`.
- [ ] I can tell if I'm inside a venv from Python code.
- [ ] Part B runs and passes `ruff check`, written without copy-paste.
