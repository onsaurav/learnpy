# Day 27: Polished CLIs with Typer & Rich

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2 |
| 2 | Level 3, Drill 1, then Drill 2 if time allows |

**Today you will:**
- Turn a typed function into a command-line program, with `--help` for free.
- Build a program with several commands (`add`, `list`, `search`).
- Show results as colourful tables and progress bars with Rich.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Setup (once)
```powershell
uv add typer
```
`rich` is already installed (Day 01). Typer uses it for pretty help and errors.

---

## Warm-up (5 min, from Days 01–26, answer before opening)
1. On Day 16, which module did you use to read command-line options?
2. What does `sys.exit(1)` signal to the shell?
3. What type hint means "a str or nothing"?
4. What does `Enum` give you over plain strings?
5. How do you get the folder a script lives in?

<details><summary>Answers</summary>

1. `argparse`.
2. The program failed (any non-zero exit code means failure).
3. `str | None`.
4. A fixed set of allowed values, so typos become errors.
5. `Path(__file__).parent`.
</details>

---

## Level 1: Beginner: one command

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **CLI** | Command-line interface: a program you run in a terminal with words and options. |
| **Argument** | A required value by position: `greet Ada`. |
| **Option** | A named value, usually optional: `greet Ada --times 3`. |
| **Flag** | An option that's just on or off: `--loud`. |
| **Exit code** | A number a program returns: 0 = success, anything else = failure. |

### Step 1: A function becomes a program
`practice/day27/demo/hello.py`:
```python
import typer

def main(name: str, times: int = 1, loud: bool = False) -> None:
    """Say hello to NAME."""
    text = f"Hello {name}!"
    for _ in range(times):
        typer.echo(text.upper() if loud else text)

if __name__ == "__main__":
    typer.run(main)
```
| Run this | You should see |
|---|---|
| `uv run practice/day27/demo/hello.py Ada` | `Hello Ada!` |
| `uv run practice/day27/demo/hello.py Ada --times 2 --loud` | `HELLO ADA!` twice |
| `uv run practice/day27/demo/hello.py --help` | a formatted help screen with the docstring |
| `uv run practice/day27/demo/hello.py Ada --times two` | an error box: `Invalid value for '--times': Input should be a valid integer, unable to parse string as an integer` |

How Typer reads your function:
| In the function | On the command line |
|---|---|
| parameter **without** default | required argument |
| parameter **with** default | option: `--times` (underscores become `-`) |
| `bool` with default | flag: `--loud` / `--no-loud` |
| the type hint | conversion and checking |
| the docstring | the help text |

> 🧠 It's the same idea as Pydantic (Day 23): **type hints become runtime checks**.

### Step 2: Help text for each parameter
```python
from typing import Annotated

def main(
    name: Annotated[str, typer.Argument(help="Who to greet")],
    times: Annotated[int, typer.Option("--times", "-t", min=1, max=10, help="How often")] = 1,
) -> None: ...
```
`Annotated[type, extra]` adds information to a type hint without changing the type. Typer reads the extra part.
`-t` is a short alias.

---

## Level 2: Intermediate: several commands

### Step 1: A `Typer` app with commands
```python
import typer

app = typer.Typer(help="Manage your snippets.")

@app.command()
def add(title: str, body: str) -> None:
    """Add a new snippet."""
    typer.echo(f"added {title}")

@app.command("list")
def list_snippets() -> None:
    """Show all snippets."""
    typer.echo("...")

if __name__ == "__main__":
    app()
```
| Run this | You should see |
|---|---|
| `uv run snippets.py --help` | both commands, with their docstrings |
| `uv run snippets.py add greet "Hello"` | `added greet` |
| `uv run snippets.py list` | `...` |

`@app.command("list")` sets the command's name. The function can't be called `list`, because that would hide the built-in `list`.

### Step 2: Errors and exit codes
```python
@app.command()
def remove(title: str) -> None:
    if title not in store:
        typer.echo(f"No snippet called {title!r}", err=True)
        raise typer.Exit(code=1)
```
- `err=True` prints to **stderr** (the error stream), so it doesn't mix with normal output.
- `raise typer.Exit(code=1)` stops with exit code 1. In PowerShell, check with `$LASTEXITCODE`.
- `typer.BadParameter("...")` gives a nicely formatted usage error.

### Step 3: Choices with an Enum
```python
class Fmt(StrEnum):
    TABLE = "table"
    JSON = "json"

@app.command("list")
def list_snippets(fmt: Fmt = Fmt.TABLE) -> None: ...
```
`--fmt xml` → an error box saying `'xml'` is not a valid value, listing `table` and `json`. (Day 22's enum, checked for free.)

### Step 4: Confirmation and prompts
`typer.confirm("Delete all?", abort=True)` asks yes/no and stops on "no".
`Annotated[str, typer.Option(prompt=True)]` asks for a value when it's missing.

---

## Level 3: Advanced: Rich output and testing

### Rich tables
```python
from rich.console import Console
from rich.table import Table

console = Console()

table = Table(title="Snippets")
table.add_column("Title", style="cyan")
table.add_column("Lines", justify="right")
table.add_row("greet", "3")
table.add_row("loop", "12")
console.print(table)
```
`console.print` understands markup: `console.print("[bold red]Error:[/] file missing")`.

### Progress bars
```python
from rich.progress import track

for item in track(items, description="Importing..."):
    process(item)
```

### Other Rich pieces worth knowing
| Tool | Use |
|---|---|
| `rich.print(obj)` | pretty-prints dicts and lists with colour |
| `console.print_json(text)` | coloured JSON |
| `rich.panel.Panel("text")` | a box around text |
| `console.status("Working...")` | a spinner, used with `with` |
| `rich.traceback.install()` | readable, coloured tracebacks |

### Testing a CLI
```python
from typer.testing import CliRunner
from snippets import app

runner = CliRunner()

def test_add() -> None:
    result = runner.invoke(app, ["add", "greet", "Hello"])
    assert result.exit_code == 0
    assert "added greet" in result.output
```
`CliRunner` runs the app in the same process and captures the output. Fast, no subprocess needed.

---

## Level 4: Expert: professional notes
- **Install your CLI as a command:** in `pyproject.toml`, `[project.scripts] snip = "learnpy.snippets:app"`, then `uv run snip add ...`.
  Your project already does this for `learnpy` (Day 01).
- **Keep the CLI thin.** Commands parse input and print output. The real logic lives in plain functions or services you can test without the CLI.
- **Stdout for data, stderr for messages.** Then `snip list --fmt json > out.json` saves only clean data.
- **`typer.Context`** and a callback (`@app.callback()`) handle global options like `--verbose` for all commands.
- **Sub-apps:** `app.add_typer(users_app, name="users")` gives `snip users add`.
- **Typer is built on Click.** For very unusual CLIs, Click's lower-level API is there.
- **Rich `Console(record=True)`** can export what was printed to HTML or text, useful for reports.
- **Exit codes matter in scripts and CI:** `0` success, `1` general failure, `2` usage error (Typer uses `2` for bad options).

---

## Pitfalls
- **Naming a command function `list` or `id`** hides built-ins. Use a different function name and give the command name in `@app.command("list")`.
- **Forgetting `if __name__ == "__main__": app()`** → the script runs and does nothing.
- **Using `print` for errors** → they mix with data. Use `typer.echo(..., err=True)` or `Console(stderr=True)`.
- **A mutable default** like `tags: list[str] = []` in a command → use `None` or `Annotated[list[str] | None, typer.Option()] = None`.
- **Expecting Rich colours in a test's output:** `CliRunner` captures plain text without colours.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| One function | `typer.run(main)` |
| App | `app = typer.Typer()` · `@app.command()` · `app()` |
| Mapping | no default → argument · default → `--option` · `bool` → flag |
| Extra info | `Annotated[int, typer.Option("--times", "-t", min=1, help="...")]` |
| Errors | `typer.echo(msg, err=True)` · `raise typer.Exit(code=1)` |
| Choices | parameter typed as a `StrEnum` |
| Rich | `Table(title=...)` · `add_column` · `add_row` · `console.print(table)` · `track(items)` |
| Test | `CliRunner().invoke(app, ["add", "x"])` → `.exit_code` `.output` |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. What does `help(typer.Option)` list as possible settings?
2. Run your `hello.py` with `--times 0` when `min=1`. What does the error say?
3. What does `Console().width` show in your terminal?
4. In a `CliRunner` test, what is `result.exception` when the command succeeds?
5. What does `typer.echo` do differently from `print`?

<details><summary>Answers</summary>

1. `help`, `min`, `max`, `prompt`, `envvar`, `show_default`, `case_sensitive` and many more.
2. `Invalid value for '--times' / '-t': Input should be greater than or equal to 1`
3. Your terminal's width in characters.
4. `None`.
5. It handles encodings and streams more safely (and `err=True` sends to stderr). For normal text they look the same.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/day27/`. All the logic is yours.

### Drill 1: Beginner: `practice/day27/convert.py`
**Goal:** a unit converter CLI.

`uv run practice/day27/convert.py 10 km mi` → `10 km = 6.214 mi`.
1. Arguments: `value` (float), `source`, `target`. Units (a `StrEnum`): lengths `km`, `mi`, `m`, `ft` and weights `kg`, `lb`.
2. Option `--digits` / `-d` (0–6, default 3).
3. Converting between kinds (`km` → `kg`) prints a clear error and exits with code 1.
4. `--help` shows good help text for every parameter.

<details><summary>Hint 1</summary>Convert everything to one base unit per kind (metres, kilograms), then to the target.</details>
<details><summary>Hint 2</summary>A dict `{Unit.KM: ("length", 1000.0), ...}` holds the kind and the factor.</details>
<details><summary>Hint 3</summary>Different kinds → `typer.echo(..., err=True)` then `raise typer.Exit(code=1)`.</details>

### Drill 2: Intermediate: `practice/day27/snippets.py`
**Goal:** a snippet manager with several commands, stored in JSON.

Commands: `add TITLE BODY [--tag TAG ...]`, `list [--tag TAG] [--fmt table|json]`, `search WORD`, `remove TITLE` (asks for confirmation, `--yes` skips).
1. Data in `practice/day27/snippets.json` (Day 09), modelled with a Pydantic model (Day 23).
2. `list` shows a Rich table: title, tags, number of lines, first line of the body.
3. Duplicate titles and missing titles → stderr message and exit code 1.

<details><summary>Hint 1</summary>A repeated option: `tag: Annotated[list[str] | None, typer.Option("--tag")] = None`.</details>
<details><summary>Hint 2</summary>Load the file at the start of each command, save at the end. Keep load/save in two small functions.</details>
<details><summary>Hint 3</summary>`--yes` is a bool option. Only call `typer.confirm` when it's False.</details>

### Drill 3: Advanced: `practice/day27/test_snippets.py`
**Goal:** test the snippet CLI without touching your real data.

1. Make the storage path configurable with an environment variable `SNIPPETS_FILE` (read at command time).
2. A fixture that points it to `tmp_path` with `monkeypatch.setenv` (Day 25).
3. Tests with `CliRunner`: add then list, duplicate add fails with exit code 1, search finds case-insensitively,
   remove with `--yes`, `list --fmt json` output parses as JSON.
4. Add `import` and `export` commands with a Rich progress bar.

<details><summary>Hint 1</summary>`os.environ.get("SNIPPETS_FILE", default_path)` inside a function, not at import time.</details>
<details><summary>Hint 2</summary>`json.loads(result.output)` checks the JSON output.</details>
<details><summary>Hint 3</summary>For the progress bar, `track(items, description=...)` around the loop.</details>

### Expert stretch goals (optional)
1. Register `snippets` as a command in `[project.scripts]` and run it as `uv run snip list`.
2. Add a global `--verbose` option with `@app.callback()` that turns on DEBUG logging (Day 26).
3. Split into sub-apps: `snip tags list`, `snip tags rename OLD NEW`.

---

## Self-check (tick honestly before saying "done")
- [ ] I can turn a typed function into a CLI **without looking at this page**.
- [ ] I know how arguments, options and flags come from the function signature.
- [ ] I can build a multi-command app and exit with an error code.
- [ ] I can show a Rich table.
- [ ] I can test a CLI with `CliRunner`.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 28: REST clients with httpx](day-28-httpx.md)
