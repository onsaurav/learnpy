# Day 01: Project Setup, uv, Virtual Environments & the REPL

**Time:** 45–75 min (it's fine to split this into two sittings: Part A and Part B)

**Today you will:**
- Install the tool `uv` and use it to create a proper Python project in this folder.
- Learn what a "virtual environment" is and why every project has its own.
- Use the Python REPL (the interactive prompt) to discover things yourself, without Google.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (2 min, just think, no pressure)
1. What do you think `"hello"[0]` gives?
2. What do you think `len([1, 2, 3])` gives?

<details><summary>Answers</summary>

1. `'h'`. Strings are sequences, and the first position is 0.
2. `3`.
</details>

---

# PART A: Set up the project (step by step)

## Level 1: Beginner: what and why

### Three words you need today
| Word | Meaning in plain language |
|---|---|
| **Interpreter** | The program that runs Python code (`python.exe`). You can have several versions installed. |
| **Package** | Code someone else wrote that you install and import, for example `rich` or `httpx`. |
| **Virtual environment (venv)** | A private folder (`.venv`) per project, holding its own Python and its own installed packages. Projects can't break each other. |

### The problem `uv` solves
On its own, Python is just one program: `python.exe`. A real project also needs:
1. **A Python version**, e.g. 3.13.
2. **Extra packages**: code other people wrote, e.g. `rich` for colored output.
3. **A private place per project** to keep those packages, so projects don't clash.
4. **A record** of exactly which package versions the project uses, so it works the same anywhere.

Without uv you'd need several separate tools for these. **uv is one program that does all four.**
You install uv **once** for the whole computer. Packages are never installed globally: they go
into each project's own `.venv` folder (`uv add` does that for you).

### What your computer will look like after setup
```
uv.exe                               ← the uv tool. Installed ONCE (Step 1). Works from any folder.

Python 3.11  (AppData\...\Python311) ← your old Python. Untouched. Ignore it.
Python 3.13  (uv's own folder)       ← downloaded by uv in Step 2. `uv python dir` shows where.

d:\workspace\practice\Python\learnpy\
    .venv\          ← THIS project's private Python + packages (created in Step 5)
    pyproject.toml  ← list of packages this project needs
    uv.lock         ← exact versions of those packages
```

### Your machine right now (status only, nothing to do here)
- Python **3.11** is installed globally. Leave it. Don't uninstall it.
- `uv` is **not installed yet**. Step 1 installs it.
- git and VS Code are installed.

---

### Step 1: Install uv
Open **PowerShell** (a new terminal) and run:
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```
- `irm` downloads uv's official install script from astral.sh. `iex` runs it.
- `-ExecutionPolicy ByPass` allows the script to run just this once. No permanent change.
- It installs `uv.exe` into `C:\Users\onsau\.local\bin` and adds that folder to PATH.
- (`winget install --id=astral-sh.uv -e` also works, but `winget` is not available on this PC.)

Then **close the terminal and open a new one**. A terminal reads the list of available
commands only when it opens, so the old one doesn't know `uv` exists yet.

✅ **Check:** run `uv --version` → you should see something like `uv 0.x.y`.

<details><summary>If `uv --version` still says "not recognized"</summary>

Run it with the full path: `C:\Users\onsau\.local\bin\uv.exe --version`.
If that works, PATH wasn't refreshed: sign out of Windows and back in (or restart VS Code fully).
</details>

### Step 2: Install a modern Python through uv
```powershell
uv python install 3.13
```
✅ **Check:** `uv python list --only-installed` shows a `cpython-3.13...` line.
(Your global 3.11 may also appear. That's fine.)

### Step 3: Go to your project folder
```powershell
cd d:\workspace\practice\Python\learnpy
```

### Step 4: Turn this folder into a uv project
```powershell
uv init --python 3.13
```
✅ **Check:** new files appear in the folder:
| File | What it is |
|---|---|
| `pyproject.toml` | The project's description: name, Python version, list of packages. |
| `.python-version` | Tells uv which Python version this project uses (`3.13`). |
| `main.py` | A sample "hello" script. |
| `README.md` | Project readme. |
| `.gitignore` | Tells git which files to ignore. (uv may also create a git repo for you.) |

> Your old `app.py` stays. You can delete it later or keep it as a scratch file.

> **This workspace actually uses the "package" layout** (`uv init --package`): instead of `main.py`
> you have `src\learnpy\__init__.py` with a `main()` function, plus `[project.scripts]` and
> `[build-system]` in `pyproject.toml`. That's the professional layout; you'll study it on Day 15.

### Step 5: Run your first script with uv
```powershell
uv run learnpy          # package layout (this workspace)
# uv run main.py        # flat layout (plain `uv init`)
```
✅ **Check:** it prints something like `Hello from learnpy!`.
Also look: a **`.venv` folder** has appeared. uv created the virtual environment
automatically on first run.

### Step 6: Add packages
One normal package (used by your code), and three "dev" tools (used only while developing):
```powershell
uv add rich
uv add --dev pytest ruff mypy
```
✅ **Check:** open `pyproject.toml`. You should now see `rich` under `dependencies`, and
`pytest`, `ruff`, `mypy` under `[dependency-groups]` → `dev`.
A new file **`uv.lock`** also appeared. It records the *exact* version of every package.

### Step 7: See what got installed
```powershell
uv tree
```
✅ **Check:** you see `rich`, and under it the packages `rich` itself needs (e.g. `pygments`).

### Step 8: Tell VS Code to use this project's Python
1. Open the folder in VS Code.
2. Press `Ctrl+Shift+P` → type **Python: Select Interpreter** → choose the one showing `.venv`
   (path ends in `.venv\Scripts\python.exe`).
3. Turn on strict type checking: `Ctrl+Shift+P` → **Preferences: Open Workspace Settings (JSON)** →
   add `"python.analysis.typeCheckingMode": "strict"`.

✅ **Check:** the bottom-right status bar of VS Code shows Python 3.13 and `.venv`.

(If you use PyCharm instead: *Settings → Project → Python Interpreter → Add → Existing → `.venv\Scripts\python.exe`*.)

### Step 9: Make sure git ignores the right things
If `.gitignore` doesn't exist (uv only creates it when it also creates the git repo), create it
in the project root. Make sure it contains at least:
```
.venv/
__pycache__/
.idea/
.ruff_cache/
.mypy_cache/
.pytest_cache/
```

🎉 **Part A done.** Take a break if you want.

---

## Level 2: Intermediate: the uv commands you'll use daily

| I want to… | Command |
|---|---|
| Run a script | `uv run path/to/script.py` |
| Open the Python prompt (REPL) | `uv run python` |
| Add a package | `uv add <name>` |
| Add a dev-only tool | `uv add --dev <name>` |
| Remove a package | `uv remove <name>` |
| Rebuild `.venv` exactly from the lock file (e.g. after cloning) | `uv sync` |
| Run a tool (like ruff) | `uv run ruff check .` |
| Run a tool **without** adding it to the project | `uvx ruff check .` |

**Which files to commit to git?**
- ✅ Commit: `pyproject.toml`, `uv.lock`, `.python-version`, your code.
- ❌ Never commit: `.venv/` (it's rebuilt anytime with `uv sync`).

**Do I need to "activate" the venv?** No, not if you use `uv run`. Activation
(`.venv\Scripts\Activate.ps1`) only changes the current terminal so that typing `python` means
the venv's Python. `uv run` does that for you every time.

---

# PART B: The REPL, your built-in documentation

## Level 1: Beginner: open it and play

### Step 1: Open the REPL
```powershell
uv run python
```
✅ You see `>>>`. That's the prompt. Type Python and press Enter to see the result immediately.

### Step 2: Try these one by one (type them, don't paste)
| Type this | You should see |
|---|---|
| `2 + 3` | `5` |
| `type(5)` | `<class 'int'>` |
| `type("hi")` | `<class 'str'>` |
| `type([1, 2])` | `<class 'list'>` |
| `"hello".upper()` | `'HELLO'` |
| `_` | `'HELLO'` (`_` = the last result, REPL only) |

### Step 3: The three discovery tools
| Tool | Question it answers |
|---|---|
| `type(x)` | "What kind of thing is x?" |
| `dir(x)` | "What can I do with x?" (lists all its attributes and methods) |
| `help(x)` | "How do I use it?" (full documentation) |

Try:
1. `dir("hello")`. You'll see a long list. Names like `__add__` (double underscores, called "dunder")
   are internal. Ignore them for now. Look for the normal names: `upper`, `split`, `strip`…
2. `help(str.split)`. Read it. Press **`q`** to leave the help screen.
3. `help(str)`. A long page. Scroll with the arrow keys or space, then press `q`.

### Step 4: Leave the REPL
Type `exit` and press Enter (or press `Ctrl+Z` then Enter on Windows).

> 🧠 **The 5-minute rule:** from today, when you forget a method, open the REPL and use
> `dir()` / `help()` for 5 minutes **before** asking Google or AI.

---

## Level 2: Intermediate: get more out of the REPL

- **Hide the dunder names** when exploring:
  `[name for name in dir(str) if not name.startswith("_")]`.
  (This is a "list comprehension". You'll learn it properly on Day 06. For now just use it as a tool.)
- **Python 3.13 REPL keys:** `F1` = help browser, `F2` = history, `F3` = paste mode.
  Arrow keys let you edit multi-line code.
- **Check a type with `isinstance`:** `isinstance(5, int)` → `True`. Better than comparing `type()`
  because it also accepts subclasses.
- **`help()` on a module:** `import math` then `help(math)` or `dir(math)`.

### Reading a signature
`help(str.split)` shows: `split(self, /, sep=None, maxsplit=-1)`
- `sep=None` means `sep` has a default value, so it's optional.
- The `/` means everything **before** it must be passed by position, not by name.
- A `*` (in other functions) means everything **after** it must be passed **by name**.
  Example: `sorted(iterable, /, *, key=None, reverse=False)` → you must write `reverse=True`.

---

## Level 3: Advanced: what a venv really is

Open `.venv` in the file explorer:
- `.venv\Scripts\python.exe` is the venv's Python (a small launcher pointing at the real 3.13 install).
- `.venv\Lib\site-packages\` is where `rich`, `pytest`, etc. were installed. Look inside.
- `.venv\pyvenv.cfg` is a text file recording which base Python it uses. Open it.

From inside Python, you can tell whether you're in a venv with the `sys` module:
- `sys.prefix` is where the *current* environment lives.
- `sys.base_prefix` is where the *base* Python install lives.
- In a venv they are **different**. In a global Python they are **the same**.
- `sys.executable` is the exact `python.exe` path running right now.
- `sys.version` is the Python version string.

### Running code: file vs module
| Command | Meaning |
|---|---|
| `uv run python app.py` | Run a file. |
| `uv run python -m pytest` | Run an installed **module** by its import name. |
| `uv run python -m pydoc str.split` | Print the docs for something, straight in the terminal. |
| `uv run python -c "print(1+1)"` | Run a one-line program. |

---

## Level 4: Expert: professional notes
- `requires-python = ">=3.13"` in `pyproject.toml` is a **promise to users** (which Pythons your
  project supports). `.python-version` is **your local choice** of which one to run. They are different things.
- `uv.lock` is cross-platform and contains hashes. It makes installs reproducible on any machine
  and in CI. That's why it's committed.
- `[dependency-groups]` (dev tools) are never published with your package. `[project] dependencies` are.
- `uv run` checks that `.venv` matches the lock file before running, and fixes it if it doesn't.
  This is why "works on my machine" problems mostly disappear.
- `sys.path` is the list of folders Python searches on `import`. With `python file.py`, the file's folder
  is first. With `python -m`, the current directory is first. This matters a lot on Day 15 (packages).

---

## Pitfalls
- **Typing `python` opens the Microsoft Store**, or runs the global 3.11 → use `uv run python`.
  You can also disable *Settings → Apps → Advanced app settings → App execution aliases → python*.
- **"Activate.ps1 cannot be loaded"** → run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once
  (or just don't activate, and use `uv run`).
- **VS Code shows "Import 'rich' could not be resolved"** → the wrong interpreter is selected (Part A, Step 8).
- **`pip install something`** → installs into the wrong Python. Always use `uv add`.
- **`"www.wow.com".lstrip("w.")` gives `'ow.com'`** → `strip`/`lstrip`/`rstrip` remove a *set of
  characters*, not a word. To remove a word at the start, use `removeprefix`.

---

## Cheat sheet (review this tomorrow morning)
```
uv python install 3.13      uv init        uv run file.py      uv run python
uv add pkg                  uv add --dev pkg                    uv remove pkg
uv sync                     uv tree        uvx tool

type(x)   dir(x)   help(x)   isinstance(x, T)   q = quit help   exit = quit REPL
sys.prefix != sys.base_prefix  → inside a venv
signature:  before /  = positional only      after *  = keyword only
commit: pyproject.toml, uv.lock, .python-version     ignore: .venv/
```

---

## REPL explorations (answer using only `dir`, `help`, and trying things)
1. Which `str` method turns `"hello world"` into `"Hello World"`?
2. What does `"  a   b  ".split()` give? And `"  a   b  ".split(" ")`? Why are they different?
3. What does `[3, 1, 2].sort()` show in the REPL? What about `sorted([3, 1, 2])`?
4. What happens with `[].pop()`?
5. `str` has three methods starting with `is` that check for numbers. Find them. Which ones say
   `True` for `"²"`?
6. Get the `sys` module and find the attribute that shows your Python version.

<details><summary>Answers</summary>

1. `"hello world".title()`
2. `['a', 'b']`: no argument means "split on any run of whitespace, drop the empty pieces".
   `['', '', 'a', '', '', 'b', '', '']`: `" "` means "split at every single space".
3. `.sort()` shows nothing, because it changes the list in place and returns `None`. `sorted()` returns a **new** list `[1, 2, 3]`.
4. `IndexError: pop from empty list`. Read the error. It tells you exactly what went wrong.
5. `isdecimal`, `isdigit`, `isnumeric`. For `"²"`: `isdigit` and `isnumeric` say `True`, `isdecimal` says `False`.
6. `import sys` then `sys.version` (or `sys.version_info` for a structured form).
</details>

---

## Drills (write every line yourself, no copy-paste)

Create the folder `practice/day01/` and put your files there.

### Drill 1: Beginner: `practice/day01/env_check.py`
**Goal:** a script that tells you about the Python it's running on.

Print three lines:
```
Python version: 3.13.x ...
Executable: D:\workspace\practice\Python\learnpy\.venv\Scripts\python.exe
Inside a virtual environment: True
```
Run it with `uv run practice/day01/env_check.py`.
Then run it with your **global** Python: `python practice/day01/env_check.py`. The last line should say `False`.

<details><summary>Hint 1</summary>Everything you need lives in one built-in module. Its name has 3 letters. Re-read Level 3.</details>
<details><summary>Hint 2</summary>`import sys` at the top. Then look at `dir(sys)` in the REPL for names containing "version", "executable", "prefix".</details>
<details><summary>Hint 3</summary>"Inside a venv" is a comparison between two `sys` attributes. The comparison result is already `True`/`False`, so you can print it directly inside an f-string: `f"Label: {expression}"`.</details>

### Drill 2: Intermediate: `practice/day01/explore.py`
**Goal:** list the public methods of built-in types.

1. Write a function `public_methods(t: type) -> list[str]` that returns the **sorted** names
   from `dir(t)` that don't start with `_`.
2. For each of `str`, `list`, `dict`, `set`, `tuple`, print the type's name and its count:
```
str     47 public methods
list    11 public methods
dict    11 public methods
...
```
3. Put the "main" code under `if __name__ == "__main__":`.

<details><summary>Hint 1</summary>Build the result with a `for` loop and an `if` (`.startswith("_")`) and `.append()`. Then use `sorted(...)`.</details>
<details><summary>Hint 2</summary>A type's name is available as an attribute: try `str.__name__` in the REPL.</details>
<details><summary>Hint 3</summary>To line up the columns, an f-string can pad: `f"{text:<8}"` pads `text` to 8 characters, left-aligned.</details>

### Drill 3: Advanced: extend `explore.py`
1. Print the methods that **both** `list` and `tuple` have, and those that **only** `list` has.
   Think about *why* `tuple` lacks them.
2. For every public `dict` method, print `name → first line of its documentation`, with names in an
   aligned column. Some objects may have no docs (`None`). Your script must not crash on those.
3. Run `uv run ruff check practice/day01`. Fix everything it reports.

<details><summary>Hint 1</summary>Turn both lists into `set`s. Sets support `&` (in both) and `-` (in first but not second).</details>
<details><summary>Hint 2</summary>To get an attribute by its string name: `getattr(dict, "get")`. Its docs are in `.__doc__`.</details>
<details><summary>Hint 3</summary>`.__doc__` can be `None`, so check it before calling string methods. To get the first line, split on `"\n"` and take index `0`.</details>

### Expert stretch goals (optional)
1. Accept type names from the command line: `uv run practice/day01/explore.py str dict`.
   Look up `sys.argv` and the `builtins` module. Print a friendly error for an unknown name.
2. Show the dict table using `rich.table.Table`. Learn its API **only** with `help(rich.table.Table)`.
3. Also print each method's signature using `inspect.signature(...)`. Some built-ins raise `ValueError`, so handle it.

---

## Self-check (tick honestly before saying "done")
- [ ] uv is installed. `uv run main.py` works in this folder.
- [ ] I can explain in one sentence what `.venv` is and why it exists.
- [ ] I know which files to commit and which to ignore.
- [ ] I can add a package and a dev tool with uv **without looking at this page**.
- [ ] I can find a method with `dir()` and read how to use it with `help()`.
- [ ] Drill 1 done. (Drills 2–3 are a bonus. It's okay to finish them tomorrow.)
