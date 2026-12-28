# Day 15: Modules, Packages & Imports

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1, and packages in Level 2 |
| 2 | Rest of Level 2, Drill 1, Level 3, then Drill 2 if time allows |

**Today you will:**
- Split a program into several files.
- Turn a folder into a package you can run.
- Understand where Python looks when you write `import`.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–14, answer before opening)
1. What does `@announce` above `def add` mean, written without the `@`?
2. What does a closure remember?
3. How do you build a path next to the current file?
4. What does `uv run learnpy` run in this project? (Day 01)
5. Which three places does Python search for a name **after** the local ones?

<details><summary>Answers</summary>

1. `add = announce(add)`
2. Names from the function it was created in.
3. `Path(__file__).parent / "name"`
4. The `main()` function in `src/learnpy/__init__.py`.
5. Enclosing, global, built-in.
</details>

---

## Level 1: Beginner: one program, several files

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Module** | One `.py` file. Its name is the file name without `.py`. |
| **Package** | A folder of modules. |
| **Import** | Load a module and make its names available. |
| **Entry point** | The place where a program starts. |

For the steps, create a folder `scratch15` in the project root and work inside it. You can delete it afterwards.

### Step 1: Make a module
Create `scratch15/shapes.py`:
```python
PI = 3.14159

def circle_area(radius: float) -> float:
    return PI * radius ** 2
```

### Step 2: Use it from another file
Create `scratch15/app.py`:
```python
# scratch15/app.py
# import shapes
# print(shapes.circle_area(2))
```
Type the last two lines without the `#`. Run it: `uv run scratch15/app.py`. ✅ You see `12.56636`.

### Step 3: The ways to import
| Form | You then write |
|---|---|
| `import shapes` | `shapes.PI` |
| `from shapes import PI` | `PI` |
| `from shapes import circle_area as area` | `area(2)` |
| `import shapes as sh` | `sh.PI` |

> 🧠 `import module` keeps it clear where a name comes from. `from module import name` is shorter. Never use
> `from module import *`: nobody can tell where the names came from.

### Step 4: Importing runs the file
Add `print("loading shapes")` as the first line of `shapes.py`, then run `app.py`. ✅ You see `loading shapes` first.

All top-level code of a module runs at the **first** import. After that, Python uses the stored module and doesn't run it again.

### Step 5: Code that runs only when started directly
Every module has a name in `__name__`. If you start the file yourself, that name is `"__main__"`.
Put this at the end of `shapes.py`:
```python
if __name__ == "__main__":
    print("testing:", circle_area(1))
```
1. `uv run scratch15/shapes.py` ✅ prints `testing: 3.14159`.
2. `uv run scratch15/app.py` ✅ doesn't print that line.

You've written this line in your drills since Day 01. Now you know why.

---

## Level 2: Intermediate: packages

### A folder becomes a package
```
scratch15/
    app.py
    shop/
        __init__.py
        pricing.py
        report.py
```
- `__init__.py` marks the folder as a package. It runs first, and it may be empty.
- You reach the modules with a dot: `from shop.pricing import total`.

### Import inside the package
In `report.py`, you need something from `pricing.py`:

| Kind | Form |
|---|---|
| Absolute | `from shop.pricing import total` |
| Relative | `from .pricing import total` |

One dot means "this package". Two dots mean "the package above". Both forms are fine. Absolute is the usual choice,
and relative is handy inside a package that may be renamed.

### Offer a clean front door
`__init__.py` can collect the important names:
```python
# shop/__init__.py
# from .pricing import total
# __all__ = ["total"]
```
Users then write `from shop import total`, and don't need to know your files.
`__all__` lists the public names.

### Run a package with `-m`
If the package contains `__main__.py`, you can run the whole folder:
```powershell
uv run python -m shop
```
`-m` means "run this module by its import name". Run it from the folder that **contains** `shop`.

### Order of imports in a file
Three groups with an empty line between them:
1. The standard library (`json`, `pathlib`)
2. Installed packages (`rich`)
3. Your own modules

`uv run ruff check --select I --fix .` sorts them for you.

---

## Level 3: Advanced: how Python finds things

### `sys.path`
On `import shop`, Python searches these places in order:
1. Modules that are already loaded (`sys.modules`).
2. Built-in modules.
3. Each folder in `sys.path`.

```python
import sys
first_places = sys.path[:3]
```
The first entry of `sys.path` depends on how you start:

| Start | First entry |
|---|---|
| `python folder/app.py` | The folder of `app.py` |
| `python -m shop` | The folder you are in |

That explains the most common import problem: `uv run scratch15/shop/report.py` fails with
`ImportError: attempted relative import with no known parent package`. Started that way, the file isn't part of a
package. Use `-m shop.report`, from inside `scratch15`.

### Why this project has a `src` folder
Your package is in `src/learnpy/`. uv installs it into `.venv` in **editable** mode, meaning Python uses your files directly. So
`import learnpy` works from any folder, and you never need to change `sys.path`.

The script name comes from `pyproject.toml`:
```
[project.scripts]
learnpy = "learnpy:main"
```
Read it as: "the command `learnpy` calls `main` in the package `learnpy`".

### Check where something comes from
| Type this | You should see |
|---|---|
| `__import__("json").__name__` | `'json'` |
| `"json" in sys.modules` | `True` |

`json.__file__` (after `import json`) shows the exact file. Use it whenever an import gives you something unexpected.

---

## Level 4: Expert: circular imports and design

A **circular import** happens when `a.py` imports `b.py` and `b.py` imports `a.py`. When `b` asks for a name from `a`,
`a` is only half loaded, and you see:
```
ImportError: cannot import name 'x' from partially initialized module 'a'
```
How to solve it, best first:
1. **Move the shared part** into a third module that both import.
2. **Merge** the two modules, if they really belong together.
3. **Import inside the function** that needs it. It works, but it's a sign of a design problem.
4. **Only needed for type hints?** Put the import under `if TYPE_CHECKING:`.

More notes:
- **Let imports point one way:** the entry point imports the services, the services import the models. Models import nothing of yours.
- **Keep top-level code light.** Importing shouldn't open files, connect to anything or print.
- **A folder without `__init__.py`** still works as a "namespace package", but tools get confused. Add the file.
- **`python -X importtime -c "import rich"`** shows which imports are slow.
- **`importlib.resources`** reads data files that ship inside a package.

---

## Pitfalls
- **Naming your file like a library.** A file called `random.py`, `json.py` or `email.py` hides the real one. Rename it.
- **Running a file inside a package directly.** Use `python -m package.module`.
- **`from settings import DEBUG`** copies the name. If `settings.DEBUG` changes later, your `DEBUG` doesn't. Use `settings.DEBUG`.
- **Changing `sys.path` in code** to make an import work. Fix the project layout instead.
- **A changed module in the REPL** isn't loaded again. Restart the REPL.
- **Dashes in file names:** `my-module.py` can't be imported. Use underscores.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Import | `import a.b` `from a import b` `from a import b as c` |
| Relative | `from .sibling import x` `from ..parent import y` |
| Start guard | `if __name__ == "__main__":` |
| Package files | `__init__.py` front door, `__main__.py` for `python -m pkg` |
| Run | `uv run python -m pkg.module` |
| Search order | loaded modules, built-in, `sys.path` |
| Public names | `__all__ = ["total"]` |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. What does `import this` print?
2. What is `__name__` in the REPL?
3. What does `len(sys.modules)` show right after starting Python? Why isn't it 0?
4. After `import learnpy`, what does `learnpy.__file__` show?
5. What does `import os.path as p; p.__name__` show?

<details><summary>Answers</summary>

1. The Zen of Python, a short list of design ideas.
2. `'__main__'`
3. Dozens. Python itself needs many modules to start.
4. The path of `src/learnpy/__init__.py`. That proves the install is editable.
5. `'ntpath'` on Windows. `os.path` is a different module on each system.
</details>

Clean up when you're finished: delete the `scratch15` folder.

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/day15/`. All the logic is yours.

### Drill 1: Beginner: `practice/day15/shop/`
**Goal:** a package made of small modules.
```
practice/day15/shop/
    __init__.py
    pricing.py      ← subtotal(prices), with_tax(amount, rate=0.08)
    report.py       ← format_line(label, amount)
    __main__.py     ← puts it together
```
Use the prices `[10.0, 15.0]`. Go to `practice/day15` and run `uv run python -m shop`. Print exactly:
```
Subtotal    25.00
With tax    27.00
```
**Requirements:** `pricing.py` and `report.py` print nothing and don't import each other. Only `__main__.py` prints.

<details><summary>Hint 1</summary>`No module named shop` means you're in the wrong folder. You must be in the one that contains `shop`.</details>
<details><summary>Hint 2</summary>`__main__.py` imports from its neighbours. Both the absolute and the relative form work here.</details>
<details><summary>Hint 3</summary>The label is 10 characters wide and the amount 7, with 2 decimals.</details>

### Drill 2: Intermediate: a front door and a self-test
Extend the same package.
1. `from shop import subtotal, with_tax` must work, and `__all__` must list exactly these two names.
2. `uv run python -m shop.pricing` prints `pricing ok` after checking a few values with `assert`. A normal import prints nothing.
3. `uv run python -m shop 5 7.5` uses the prices from the command line instead of the fixed ones. It prints:
```
Subtotal    12.50
With tax    13.50
```
4. With `uv run python -m shop abc`, it prints `not a price: 'abc'` and ends with exit code 1.

<details><summary>Hint 1</summary>`sys.argv[1:]` holds the arguments as text. An empty list is falsy (Day 05).</details>
<details><summary>Hint 2</summary>For the self-test, think of the special `__name__`.</details>
<details><summary>Hint 3</summary>`sys.exit("text")` prints the text and ends with exit code 1. In PowerShell, `$LASTEXITCODE` shows the code.</details>

### Drill 3: Advanced: break it, then fix it: `practice/day15/school/`
**Goal:** create a circular import on purpose, understand it, and remove it.
1. Write `students.py` and `courses.py`. A function in `students.py` uses a constant `MAX_COURSES` from `courses.py`. A function in
   `courses.py` uses a constant `MIN_AGE` from `students.py`. Both use `from … import …` at the top.
2. Run `uv run python -c "import school.students"` from `practice/day15`. Read the error, and write down in a comment which module was half loaded and why.
3. Fix it with a better structure, without moving any import into a function.
4. Write `school/NOTES.md` with 3 lines: the cause, your fix, and why it's better than importing inside the function.

<details><summary>Hint 1</summary>Follow the imports with your finger: who starts, who is asked next, and what exists at that moment?</details>
<details><summary>Hint 2</summary>What do both modules really need from each other: functions, or only the constants?</details>
<details><summary>Hint 3</summary>A third module that imports nothing of yours can never be part of a circle.</details>

### Expert stretch goals (optional)
1. Turn one of your earlier drills into a command in `[project.scripts]`, and run it with `uv run <name>`.
2. Write a script that lists every module a program loaded, with its file, using `sys.modules`.
3. Build a plugin system: import every module in a folder with `importlib` and `pkgutil`, and collect their commands (Day 14).

---

## Self-check (tick honestly before saying "done")
- [ ] I can explain what `if __name__ == "__main__":` does.
- [ ] I can create a package and run it with `python -m` **without looking at this page**.
- [ ] I know what `__init__.py` and `__main__.py` are for.
- [ ] I can explain why running a file inside a package can break its imports.
- [ ] I can name two ways to fix a circular import.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Review 3](review-3-days-01-15.md) before Day 16.
