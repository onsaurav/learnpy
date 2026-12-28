# Day 16: Checkpoint: A Zero-Search Command-Line Tool

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Levels 1–2 (`argparse`), then Stages 1–2 of the project |
| 2 | Stages 3–4, clean-up, then say "review" |

**Today you will:**
- Learn one last tool: `argparse`, for command-line options.
- Build a complete program from everything in Phase 1.
- Do it without a browser and without AI. Only `help()`, `dir()` and your own memory.

This is not an exam. It shows you what already sticks and what needs another round.

> **If you're stuck for more than 10 minutes**, write a comment saying what you're missing, and go on with something else.

---

## Warm-up (5 min, from Days 01–15, answer before opening)
1. How do you loop over a file line by line, with the right encoding?
2. What gives you the 5 most common elements?
3. How do you write a dict as readable JSON?
4. What does `sys.exit("text")` do?
5. How do you write a named group in a regex?

<details><summary>Answers</summary>

1. `with path.open(encoding="utf-8") as f:` then `for line in f:`
2. `Counter(items).most_common(5)`
3. `json.dumps(data, indent=2)`
4. Prints the text and ends the program with exit code 1.
5. `(?P<name>...)`
</details>

---

## Level 1: Beginner: what `argparse` does

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **CLI** | Command-line interface: a program you use by typing in a terminal. |
| **Positional argument** | A value identified by its place: `tool app.log`. |
| **Option** | A value with a name: `--top 5`. |
| **Flag** | An option without a value. It's on or off: `--verbose`. |
| **Exit code** | A number a program leaves behind. 0 means success. |

### Step 1: A first parser
```python
import argparse
parser = argparse.ArgumentParser(description="Demo tool")
parser.add_argument("path")
parser.add_argument("--top", type=int, default=5)
```
In the REPL you can test it with a list, without a terminal:
```python
args = parser.parse_args(["app.log", "--top", "3"])
```
| Type this | You should see |
|---|---|
| `args.path` | `'app.log'` |
| `args.top` | `3` |

`type=int` converts the text for you. If someone types `--top abc`, `argparse` prints a clear message and stops.

### Step 2: In a real program
`parser.parse_args()` without a list reads what the user typed. You also get `--help` for free.

---

## Level 2: Intermediate: what you'll need for the project
| You want | Use |
|---|---|
| A path object | `type=Path` |
| A flag | `action="store_true"` |
| Only certain values | `choices=["text", "json"]` |
| A short form | `add_argument("-t", "--top")` |
| Zero or more values | `nargs="*"` |
| An error message in the same style | `parser.error("message")`, which ends with exit code 2 |

Options with a dash get an underscore: `--min-level` becomes `args.min_level`.

---

## Level 3: Advanced: a testable structure
```python
def main(argv: list[str] | None = None) -> int:
    args = parser.parse_args(argv)
    return 0
```
- `argv=None` reads the real command line. In tests, you pass a list.
- `main` **returns** the exit code. The last lines of the file are `if __name__ == "__main__":` and `sys.exit(main())`.
- Keep three jobs apart: **read** the input, **calculate**, **show** the result. Only the last one prints.

## Level 4: Expert: good manners for tools
- Results go to standard output. Error messages go to `sys.stderr`, so they don't end up in a file when the user redirects the output.
- Exit codes: 0 for success, 1 for a problem, 2 for wrong usage.
- Never show a traceback for a normal mistake, such as a missing file.
- Read input as a stream, so big files work too.

---

## Pitfalls
- **`type=bool` doesn't work as expected:** `"False"` is a non-empty text, so it's true. Use `action="store_true"`.
- **`parse_args()` in the REPL** reads the REPL's own arguments. Pass a list.
- **Name conflicts:** don't call your file `argparse.py`.
- **`parser.error` raises `SystemExit`**, so the code after it doesn't run.

---

## Cheat sheet
| Group | Know by heart |
|---|---|
| Create | `parser = argparse.ArgumentParser(description="...")` |
| Positional | `parser.add_argument("path", type=Path)` |
| Option | `parser.add_argument("--top", type=int, default=5)` |
| Flag | `parser.add_argument("--json", action="store_true")` |
| Read | `args = parser.parse_args(argv)` |
| Finish | `sys.exit(main())` |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. What does `parser.print_help()` show?
2. What happens with `parser.parse_args([])`?
3. What does `vars(args)` give?

<details><summary>Answers</summary>

1. The help text, built from your arguments.
2. It prints a usage message saying `path` is required, then raises `SystemExit`.
3. A dict of all the arguments.
</details>

---

## Drills: the project, `practice/day16/logstat.py`

**The rules:** no browser, no AI, no lesson pages from other days. `help()` and `dir()` are allowed.

**Goal:** a tool that summarises a log file.

Create `practice/day16/app.log` by hand:
```
2026-12-27 10:15:02 INFO [auth] login ok
2026-12-27 10:15:09 ERROR [payments] card declined
2026-12-27 10:16:44 WARNING [search] slow reply
this line is broken
2026-12-27 10:17:01 ERROR [payments] card declined
2026-12-27 10:18:30 ERROR [auth] token expired
2026-12-28 08:00:00 INFO [auth] login ok
```

### Drill 1: Beginner: Stage 1: count the levels
Go to `practice/day16` and run `uv run logstat.py app.log`. Print exactly:
```
Lines:   7 (1 skipped)
ERROR    3
INFO     2
WARNING  1
```
The highest count comes first.

<details><summary>Hint 1</summary>Get one line parsed correctly in the REPL before you write the loop.</details>
<details><summary>Hint 2</summary>One function turns a line into its parts, or `None` if it doesn't fit.</details>

### Drill 2: Intermediate: Stages 2 and 3: options and errors
**Stage 2:** add these options:

| Option | Effect |
|---|---|
| `--level ERROR` | Count only lines of this level. Only the three known levels are allowed |
| `--top N` | Also show the N most common messages |

`uv run logstat.py app.log --level ERROR --top 2` prints exactly:
```
Lines:   7 (1 skipped)
ERROR    3
Top messages:
  2x [payments] card declined
  1x [auth] token expired
```

**Stage 3:** handle mistakes without a traceback:

| Situation | What happens |
|---|---|
| The file doesn't exist | `file not found: nope.log` on stderr, exit code 1 |
| `--top 0` or below | A usage message, exit code 2 |
| An empty file | `Lines:   0 (0 skipped)`, exit code 0 |

<details><summary>Hint 1</summary>Keep parsing, counting and printing in separate functions. Then each option changes only one of them.</details>
<details><summary>Hint 2</summary>A generator that yields parsed records lets you filter before counting. Skipped lines need their own count.</details>

### Drill 3: Advanced: Stage 4: JSON output and time range
1. `--json` prints the same information as JSON instead of text, and nothing else.
   `uv run logstat.py app.log --json` prints exactly:
```
{
  "lines": 7,
  "skipped": 1,
  "levels": {
    "ERROR": 3,
    "INFO": 2,
    "WARNING": 1
  },
  "first": "2026-12-27T10:15:02",
  "last": "2026-12-28T08:00:00"
}
```
2. `--since 2026-12-28` counts only lines from that day on. A bad date gives a usage message with exit code 2.
3. `uv run ruff check logstat.py` and `uv run mypy --strict logstat.py` report no problems.

<details><summary>Hint 1</summary>Build one summary object first. Text and JSON are then only two ways to show it.</details>
<details><summary>Hint 2</summary>`type=` accepts any function that takes a text and raises `ValueError` for bad input, for example `date.fromisoformat`.</details>

### Expert stretch goals (optional)
1. Accept several files, and `-` for standard input.
2. Split the program into a package and add it to `[project.scripts]` (Day 15).
3. Create a log file of 1,000,000 lines and check that memory use stays low.

---

## You pass when
- [ ] Stages 1–3 work exactly as described.
- [ ] No normal mistake shows a traceback.
- [ ] Every function has type hints and does one job.
- [ ] You can explain every line.
- [ ] You wrote down everything you had to look up.

Then say **"review day 16"**. Bring your list of things you looked up. It decides what we repeat in Phase 2.

🎉 **When this is done, Phase 1 is complete.** Next is Day 17, classes.
