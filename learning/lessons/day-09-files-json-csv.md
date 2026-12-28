# Day 09: Files, JSON & CSV

**Time:** 3 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up and Level 1 |
| 2 | Level 2 and Drill 1 |
| 3 | Level 3, then Drill 2 if time allows |

**Today you will:**
- Work with file paths using `pathlib`.
- Read and write text, JSON and CSV files.
- Handle missing files, broken files and different encodings.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–08, answer before opening)
1. What is the difference between `str` and `bytes`? Which encoding is the normal choice?
2. When does `finally` run?
3. How do you keep the original error when raising your own?
4. What does `except (KeyError, ValueError):` do?
5. How do you total amounts per category in a dict?

<details><summary>Answers</summary>

1. `str` is text, `bytes` is raw data. UTF-8.
2. Always, with or without an error.
3. `raise MyError("...") from error`
4. Handles either of the two types.
5. `totals[c] = totals.get(c, 0) + amount`
</details>

---

## Level 1: Beginner: paths and text files

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Path** | The address of a file or folder. |
| **Working directory** | The folder your program runs in. Relative paths start from there. |
| **Absolute path** | A full address, starting from the drive: `D:\data\a.txt`. |
| **JSON** | A text format for nested data. It looks like dicts and lists. |
| **CSV** | A text format for tables. One row per line, with commas between values. |

### Step 1: Make a path
```python
from pathlib import Path
folder = Path("scratch")
file = folder / "notes.txt"
```
The `/` joins paths. It works on every operating system.

| Type this | You should see |
|---|---|
| `file.name` | `'notes.txt'` |
| `file.stem` | `'notes'` |
| `file.suffix` | `'.txt'` |
| `file.parent == folder` | `True` |
| `file.exists()` | `False` |

A path is only an address. Creating a `Path` doesn't create a file.

### Step 2: Create a folder and write a file
```python
folder.mkdir(exist_ok=True)
file.write_text("first\nsecond\n", encoding="utf-8")
```
✅ The REPL shows `13`, the number of characters written. Look in your project folder: the file is there.
`write_text` **replaces** everything that was in the file.

### Step 3: Read it back
| Type this | You should see |
|---|---|
| `file.read_text(encoding="utf-8")` | `'first\nsecond\n'` |
| `file.read_text(encoding="utf-8").splitlines()` | `['first', 'second']` |

> 🧠 **Always write `encoding="utf-8"`.** Without it, Python 3.13 on Windows uses an older Windows encoding, and
> characters like `é` or `…` can break.

### Step 4: Read line by line with `with`
```python
with file.open(encoding="utf-8") as f:
    for line in f:
        print(line.rstrip("\n"))
```
✅ You see `first` and `second`. `with` closes the file for you, even if an error occurs.
Each line still has its `\n` at the end, so remove it.

### Step 5: Add to a file
```python
with file.open("a", encoding="utf-8") as f:
    f.write("third\n")
```
| Mode | Meaning |
|---|---|
| `"r"` | Read (the default) |
| `"w"` | Write, **emptying the file first** |
| `"a"` | Append at the end |
| `"x"` | Create, and fail if it already exists |
| `"rb"`, `"wb"` | The same with `bytes` instead of text |

---

## Level 2: Intermediate: folders, JSON and CSV

### Finding files
| Code | What it gives |
|---|---|
| `folder.iterdir()` | Everything directly in the folder |
| `folder.glob("*.txt")` | Matching files in this folder |
| `folder.rglob("*.txt")` | Matching files in this folder and all subfolders |

These give one path at a time, in no fixed order. Use `sorted(folder.glob("*.txt"))`.

Other useful methods: `is_file()`, `is_dir()`, `stat().st_size` (bytes), `rename(new)`,
`unlink(missing_ok=True)` (deletes the file) and `with_suffix(".json")`.

To create a whole chain of folders: `path.mkdir(parents=True, exist_ok=True)`.

### JSON
```python
import json
data = {"name": "Zoë", "tags": ["a", "b"], "active": True, "note": None}
text = json.dumps(data, indent=2, ensure_ascii=False)
```
| Function | Direction |
|---|---|
| `json.dumps(obj)` | Python → text |
| `json.loads(text)` | text → Python |
| `json.dump(obj, f)` | Python → open file |
| `json.load(f)` | open file → Python |

> 🧠 The **s** in `dumps` and `loads` stands for "string".

| Type this | You should see |
|---|---|
| `json.loads('{"a": [1, null, true]}')` | `{'a': [1, None, True]}` |
| `json.dumps({"a": None})` | `'{"a": null}'` |

`indent=2` makes it readable. `ensure_ascii=False` keeps `ë` as it is.

### CSV
Never split CSV lines yourself. A value may contain a comma inside quotes. Use the `csv` module:
```python
import csv
people = folder / "people.csv"
people.write_text('name,city\nAda,"London, UK"\n', encoding="utf-8")
with people.open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
```
✅ `rows` is `[{'name': 'Ada', 'city': 'London, UK'}]`.

- `DictReader` uses the first line as the keys.
- **Every value is a `str`.** Convert numbers yourself.
- Always open CSV files with `newline=""`. The `csv` module handles line endings itself.

Writing:
```python
with (folder / "out.csv").open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["name", "age"])
    writer.writeheader()
    writer.writerow({"name": "Ada", "age": 36})
```

---

## Level 3: Advanced: when files misbehave

### Paths relative to your script
`Path("data.csv")` starts from the **working directory**, not from your script's folder. To find a file next to the script:
```python
# inside a .py file:
# HERE = Path(__file__).parent
# DATA = HERE / "data" / "expenses.csv"
```
`__file__` is the path of the current file. It doesn't exist in the REPL.

### The errors to expect
| Error | When |
|---|---|
| `FileNotFoundError` | The file, or its folder, doesn't exist |
| `PermissionError` | Not allowed, or it's open in another program |
| `IsADirectoryError` | It's a folder (on Windows you get `PermissionError`) |
| `UnicodeDecodeError` | Wrong encoding |
| `json.JSONDecodeError` | The JSON is broken. It's a kind of `ValueError` |

The first three are kinds of `OSError`, so `except OSError:` catches them all.

Don't check `exists()` before opening. The file could vanish in between. Just try, and handle the error (EAFP, Day 08).

### Big files
`read_text()` loads the whole file into memory. Looping over the open file keeps only one line at a time.
For a file of several gigabytes, that makes the difference between working and crashing.

### Encodings in practice
- Files from Excel often start with an invisible mark, the **BOM**. Read them with `encoding="utf-8-sig"`.
- If you see `Ã©` instead of `é`, UTF-8 bytes were decoded with the wrong encoding.
- `errors="replace"` works here too (Day 02).

### What JSON can't hold
JSON has only text, numbers, true/false, null, lists and objects.

| Type this | You should see |
|---|---|
| `json.loads(json.dumps({1: "a"}))` | `{'1': 'a'}` |
| `json.loads(json.dumps((1, 2)))` | `[1, 2]` |

Keys become strings and tuples become lists. Dates, sets and `Path` objects raise `TypeError`.
Give `json.dumps` a function to convert them: `json.dumps(data, default=str)`.

---

## Level 4: Expert: professional notes

### Write safely
If your program crashes during `write_text`, the file is left half written. The safe pattern:
1. Write to a temporary file **in the same folder**.
2. Swap it in with `temp.replace(target)`.

`replace` swaps the files in one step. Readers see the old file or the new one, never a half.

### More notes
- **`tempfile.TemporaryDirectory()`** gives you a folder that deletes itself. It's great for experiments.
- **Reading many small JSON records?** Use one JSON object per line ("JSON Lines"). You can then append and stream.
- **`uv run python -X warn_default_encoding file.py`** warns about every missing `encoding=`.
- **Never use `pickle` on data you don't trust.** Loading it can run code.
- **`shutil`** has the big operations: `copy2`, `copytree`, `rmtree`. `rmtree` deletes a folder tree for good.
- **Money in JSON:** `parse_float=decimal.Decimal` in `json.loads` avoids float rounding.

---

## Pitfalls
- **Mode `"w"` empties the file immediately**, even if you never write anything.
- **`"C:\new\table"`** contains a newline and a tab. Use `/` or a raw string `r"C:\new\table"` (Day 02).
- **Blank lines between CSV rows on Windows** mean you forgot `newline=""`.
- **`"9" < "10"` is `False`** for CSV text. Convert before you compare.
- **Calling `f.read()` twice** gives `''` the second time. You're already at the end of the file.
- **Appending a JSON object to a JSON file** breaks it. Load, change, then write everything.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Path | `Path("a") / "b.txt"` `.name` `.stem` `.suffix` `.parent` |
| Text | `p.read_text(encoding="utf-8")` `p.write_text(s, encoding="utf-8")` |
| Lines | `with p.open(encoding="utf-8") as f:` then `for line in f:` |
| Folders | `mkdir(parents=True, exist_ok=True)` `iterdir` `glob` `rglob` |
| JSON | `json.loads(text)` `json.dumps(obj, indent=2, ensure_ascii=False)` |
| CSV | `csv.DictReader(f)` `csv.DictWriter(f, fieldnames=[...])`, `newline=""` |
| Next to the script | `Path(__file__).parent / "data"` |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. What does `Path.cwd()` show? And `Path.home()`?
2. What does `Path("a/b/c.tar.gz").suffix` give? And `.suffixes`?
3. What does `Path("a") / "/b"` give? Is that a surprise?
4. What does `json.loads("{'a': 1}")` do? Why?
5. How do you get the size of `notes.txt` in bytes?

<details><summary>Answers</summary>

1. The working directory and your user folder.
2. `'.gz'` and `['.tar', '.gz']`
3. Just the `/b` path. A path that starts from the root replaces everything before it.
4. Raises `JSONDecodeError`. JSON allows only double quotes.
5. `file.stat().st_size`
</details>

Clean up when you're finished: delete the `scratch` folder.

---

## Drills (write every line yourself, no copy-paste)

Create the folder `practice/day09/`. All the logic is yours.

### Drill 1: Beginner: `practice/day09/expenses.py`
**Goal:** turn a CSV of expenses into a JSON summary.

First create `practice/day09/data/expenses.csv` by hand:
```
date,category,amount
2026-12-01,food,12.50
2026-12-02,travel,40.00
2026-12-03,food,7.25
2026-12-05,books,19.99
```
Your script reads it and writes `practice/day09/data/summary.json`, which must contain exactly:
```
{
  "count": 4,
  "total": 79.74,
  "by_category": {
    "books": 19.99,
    "food": 19.75,
    "travel": 40.0
  }
}
```
**Requirements:** it works no matter which folder you run it from. Round amounts to 2 decimals. Categories are sorted.

<details><summary>Hint 1</summary>For "any folder", build the paths from `__file__`.</details>
<details><summary>Hint 2</summary>`DictReader` gives strings. Convert the amount with `float` before you add.</details>
<details><summary>Hint 3</summary>Work in three steps: read the rows into a list, build one summary dict, then write it. The totals are the counting pattern from Day 04.</details>

### Drill 2: Intermediate: `practice/day09/folder_report.py`
**Goal:** report which file types a folder contains.

Write `scan(folder: Path) -> dict[str, tuple[int, int]]` that maps each suffix to (number of files, total bytes),
including subfolders. Run it on this project's `learning` folder. The output looks like this, but your numbers will differ:
```
.md     22 files    171,402 bytes
total   22 files    171,402 bytes
Biggest: day-02-strings-slicing-fstrings.md
```
**Requirements:**
1. The largest total comes first. Files without a suffix are listed as `(none)`.
2. If the folder doesn't exist, print a friendly message instead of a traceback.
3. Skip anything inside a folder called `__pycache__`.

<details><summary>Hint 1</summary>`rglob("*")` gives folders too, so filter with `is_file()`.</details>
<details><summary>Hint 2</summary>`path.parts` is a tuple of all the folder names in a path.</details>
<details><summary>Hint 3</summary>`rglob` on a missing folder may simply find nothing. Decide where to check, and which error to raise.</details>

### Drill 3: Advanced: `practice/day09/notes_store.py`
**Goal:** a small store that never loses data.
1. `load(path: Path) -> list[str]` returns the notes. A missing file means an empty list. If the JSON is broken,
   rename the file to end in `.bad` and return an empty list.
2. `save(path: Path, notes: list[str]) -> None` uses the safe pattern from Level 4 and creates missing folders.
3. The main code uses a temporary folder. It saves two notes, reloads them, breaks the file on purpose, then loads again.

Print exactly:
```
Missing file: []
Reloaded: ['buy milk', 'call Zoë']
Broken file: []
Files now: ['notes.bad']
```

<details><summary>Hint 1</summary>`load` has two different `except` blocks, for two different problems.</details>
<details><summary>Hint 2</summary>`with_suffix` builds both names you need: the temporary one and the `.bad` one.</details>
<details><summary>Hint 3</summary>If "Files now" also shows a temporary file, your `save` didn't swap it in. Use `replace`, not a copy.</details>

### Expert stretch goals (optional)
1. Write `tail(path, n)` that returns the last `n` lines of a big file without keeping all lines in memory.
2. Find duplicate files in a folder by comparing `hashlib.sha256` of their bytes. Compare sizes first to save time.
3. Convert a CSV to JSON Lines, handling one row at a time.

---

## Self-check (tick honestly before saying "done")
- [ ] I can join paths, and read and write a text file **without looking at this page**.
- [ ] I always write `encoding="utf-8"`, and I can explain why.
- [ ] I know the difference between `json.load` and `json.loads`.
- [ ] I can read a CSV with `DictReader` and convert its values.
- [ ] I know why a path should be built from `__file__`.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)
