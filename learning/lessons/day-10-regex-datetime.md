# Day 10: Text Patterns (`re`) & Time (`datetime`)

**Time:** 4 sittings of about 45 min. This day has two halves, 10a and 10b.

| Sitting | You do |
|---|---|
| 1 | Warm-up, then 10a Levels 1–2 |
| 2 | 10a Level 3 and Drill 1a |
| 3 | 10b Levels 1–2 |
| 4 | 10b Level 3 and Drill 1b, then Drill 2 if time allows |

**Today you will:**
- Find and replace text by pattern instead of by exact words.
- Create, format and calculate with dates and times.
- Handle time zones without getting the hour wrong.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–09, answer before opening)
1. What does the `r` in `r"C:\new"` do?
2. How do you read a text file safely with `pathlib`?
3. What does `"a-b-c".split("-", 1)` give?
4. Which types does `csv.DictReader` give you for numbers?
5. What does `raise X from error` do?

<details><summary>Answers</summary>

1. Makes a raw string, so backslashes stay as they are.
2. `path.read_text(encoding="utf-8")`
3. `['a', 'b-c']`
4. `str`. You convert them yourself.
5. Raises `X` and keeps the original error as its cause.
</details>

---

# PART 10a: Regular expressions

## Level 1: Beginner: your first patterns

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Regular expression (regex)** | A small language that describes what text looks like. |
| **Pattern** | One such description, for example `\d+`. |
| **Match** | A piece of text that fits the pattern. |
| **Group** | A part of the pattern in round brackets, which you can pull out. |

### Step 1: Search for something
```python
import re
text = "Order 42 shipped, order 7 waiting"
m = re.search(r"\d+", text)
```
| Type this | You should see |
|---|---|
| `m.group()` | `'42'` |
| `m.start()` | `6` |

`\d` means "a digit" and `+` means "one or more". `search` finds the **first** match.

> 🧠 Always write patterns as raw strings: `r"..."`. Otherwise Python may change the backslashes first.

### Step 2: No match gives `None`
| Type this | You should see |
|---|---|
| `re.search(r"\d+", "none here") is None` | `True` |

So always check before using it: `if m:` or `if (m := re.search(...)):`.

### Step 3: Learn the building blocks
| Symbol | Matches |
|---|---|
| `\d` | A digit |
| `\w` | A letter, digit or underscore |
| `\s` | A space, tab or newline |
| `.` | Any character except a newline |
| `[abc]` | One of these characters |
| `[^abc]` | One character that is **not** one of these |
| `^` and `$` | The start and the end |
| `\b` | The edge of a word |

| Repeat | Meaning |
|---|---|
| `+` | One or more |
| `*` | Zero or more |
| `?` | Zero or one |
| `{3}` | Exactly 3 |
| `{2,4}` | 2 to 4 |

To match a special character itself, put a backslash before it: `\.` is a real dot.

### Step 4: Find all matches
| Type this | You should see |
|---|---|
| `re.findall(r"\d+", text)` | `['42', '7']` |
| `re.findall(r"\b\w{5}\b", text)` | `['Order', 'order']` |

---

## Level 2: Intermediate: groups and replacing

### Pull out parts with groups
```python
m = re.search(r"(\w+)@(\w+)\.com", "mail ada@example.com now")
```
| Type this | You should see |
|---|---|
| `m.group(0)` | `'ada@example.com'` |
| `m.group(1)` | `'ada'` |
| `m.groups()` | `('ada', 'example')` |

Group 0 is always the whole match.

### `search`, `match`, `fullmatch`
| Function | The pattern must fit |
|---|---|
| `re.search` | Anywhere in the text |
| `re.match` | At the start |
| `re.fullmatch` | The whole text |

Use `fullmatch` to **check** input:

| Type this | You should see |
|---|---|
| `bool(re.fullmatch(r"\d{4}", "2026"))` | `True` |
| `bool(re.fullmatch(r"\d{4}", "2026x"))` | `False` |

### Replace with `sub`
| Type this | You should see |
|---|---|
| `re.sub(r"\s+", " ", "a   b \t c")` | `'a b c'` |
| `re.sub(r"(\w+) (\w+)", r"\2 \1", "Ada Lovelace")` | `'Lovelace Ada'` |

`\1` and `\2` in the replacement mean "what group 1 / group 2 matched".

### Split by pattern
| Type this | You should see |
|---|---|
| `re.split(r"[,;]\s*", "a, b;c")` | `['a', 'b', 'c']` |

---

## Level 3: Advanced: named groups and greed

### Named groups
`(?P<name>...)` gives a group a name. This is much easier to read:
```python
DATE = re.compile(r"(?P<year>\d{4})-(?P<month>\d{2})")
m = DATE.search("due 2026-12")
```
| Type this | You should see |
|---|---|
| `m["year"]` | `'2026'` |
| `m.groupdict()` | `{'year': '2026', 'month': '12'}` |

`re.compile` stores a pattern under a name. Do this for patterns you use often.

### `finditer`: all matches, with details
`findall` gives only text. `finditer` gives match objects, so you can use groups and positions:
```python
found = [m["year"] for m in DATE.finditer("2026-12 and 2027-01")]
```
✅ `found` is `['2026', '2027']`.

### Greedy vs lazy
`+` and `*` take **as much as possible**. Add `?` to take as little as possible:

| Type this | You should see |
|---|---|
| `re.findall(r"<.+>", "<a><b>")` | `['<a><b>']` |
| `re.findall(r"<.+?>", "<a><b>")` | `['<a>', '<b>']` |

### Flags
| Flag | Effect |
|---|---|
| `re.IGNORECASE` | Upper and lower case are the same |
| `re.MULTILINE` | `^` and `$` work on every line |
| `re.VERBOSE` | You can add spaces and comments inside the pattern |

### Replace using a function
`sub` accepts a function. It receives each match and returns the new text:

| Type this | You should see |
|---|---|
| `re.sub(r"\d+", lambda m: str(int(m.group()) * 2), "a1 b20")` | `'a2 b40'` |

## Level 4: Expert: notes on `re`
- **Use string methods first.** `in`, `startswith`, `split` and `partition` are clearer when they're enough.
- **Some patterns become extremely slow.** Nested repeats like `(a+)+$` can take exponentially longer on text that
  almost matches. Never run patterns supplied by strangers.
- **Don't parse HTML, JSON or CSV with regex.** Use a real parser.
- **`\d` also matches digits of other scripts.** Use `[0-9]` or `re.ASCII` if you mean only 0–9.
- **Lookahead:** `(?=...)` checks what follows without including it in the match.

🎉 **10a done.** Do Drill 1a now, then take a break.

---

# PART 10b: Dates and times

## Level 1: Beginner: creating dates

### Words you need today
| Word | Meaning in plain language |
|---|---|
| `date` | A calendar day, without a time. |
| `datetime` | A day and a time. |
| `timedelta` | A length of time, for example 3 days. |
| **UTC** | The world's reference time. It has no daylight saving. |
| **Aware / naive** | A datetime with / without a time zone. |

### Step 1: Make some
```python
from datetime import date, datetime, timedelta, UTC
day = date(2026, 12, 27)
moment = datetime(2026, 12, 27, 14, 30)
```
| Type this | You should see |
|---|---|
| `day.year` | `2026` |
| `day.isoformat()` | `'2026-12-27'` |
| `moment.hour` | `14` |
| `moment.date() == day` | `True` |

Now try `date.today()` and `datetime.now()`. ✅ You see today's date and the current time.

### Step 2: Calculate
| Type this | You should see |
|---|---|
| `day + timedelta(days=7)` | `datetime.date(2027, 1, 3)` |
| `(date(2027, 1, 1) - day).days` | `5` |
| `date(2026, 1, 1) < day` | `True` |

Subtracting two dates gives a `timedelta`.

### Step 3: Date → text
| Type this | You should see |
|---|---|
| `f"{day:%d/%m/%Y}"` | `'27/12/2026'` |
| `f"{day:%a %d %b %Y}"` | `'Sun 27 Dec 2026'` |
| `moment.strftime("%H:%M")` | `'14:30'` |

The f-string spec (Day 02) and `strftime` use the same codes.

---

## Level 2: Intermediate: text → date

> 🧠 str**f**time = **f**ormat (date → text). str**p**time = **p**arse (text → date).

| Type this | You should see |
|---|---|
| `datetime.strptime("27/12/2026", "%d/%m/%Y").date()` | `datetime.date(2026, 12, 27)` |
| `date.fromisoformat("2026-12-27")` | `datetime.date(2026, 12, 27)` |
| `datetime.fromisoformat("2026-12-27T14:30:00").minute` | `30` |

The ISO format `YYYY-MM-DD` is the best one to store, because everyone reads it the same way, and sorting it as text
also sorts it by date. Bad input raises `ValueError`.

| Code | Meaning | Code | Meaning |
|---|---|---|---|
| `%Y` | Year, 4 digits | `%H` | Hour 00–23 |
| `%m` | Month 01–12 | `%M` | Minute |
| `%d` | Day 01–31 | `%S` | Second |
| `%b` | Short month name | `%a` | Short weekday name |

> 🧠 `%m` is month and `%M` is minute.

### Working with `timedelta`
| Type this | You should see |
|---|---|
| `timedelta(hours=1, minutes=30).total_seconds()` | `5400.0` |
| `str(timedelta(minutes=95))` | `'1:35:00'` |
| `timedelta(hours=1) / timedelta(minutes=20)` | `3.0` |

There is no "1 month" timedelta, because months have different lengths.

---

## Level 3: Advanced: time zones

### Setup on Windows
Windows doesn't provide time zone data to Python, so add a package once:
```powershell
uv add tzdata
```
Without it, `ZoneInfo("Europe/London")` raises `ZoneInfoNotFoundError`.

### Aware vs naive
```python
from zoneinfo import ZoneInfo
naive = datetime(2026, 7, 1, 12, 0)
aware = datetime(2026, 7, 1, 12, 0, tzinfo=UTC)
```
| Type this | You should see |
|---|---|
| `naive.tzinfo is None` | `True` |
| `aware.isoformat()` | `'2026-07-01T12:00:00+00:00'` |

`naive < aware` raises `TypeError`. Python can't compare a time with an unknown zone.

### Convert with `astimezone`
| Type this | You should see |
|---|---|
| `aware.astimezone(ZoneInfo("Asia/Tokyo")).hour` | `21` |
| `aware.astimezone(ZoneInfo("Europe/London")).hour` | `13` |

It's the **same moment**, shown on a different clock.

- `replace(tzinfo=...)` only sticks a label on. It doesn't change the hour. Use it when you **know** the zone of a naive time.
- `astimezone(...)` converts to another zone.

### The rule for real programs
1. Get the current time with `datetime.now(UTC)`.
2. Store and calculate in UTC.
3. Convert to the user's zone only when you display it.

## Level 4: Expert: notes on time
- **Daylight saving:** once a year a local hour happens twice, and once a year an hour doesn't exist. `fold=1` selects the second one.
- **Adding `timedelta(days=1)` to a local time** keeps the clock time, even if the day has 23 or 25 hours.
  For exactly 24 hours, calculate in UTC.
- **Future meetings:** store the local time **and** the zone name. Governments change their rules.
- **`time.perf_counter()`** is the right clock for measuring how long code takes. `datetime.now()` can jump.
- **`datetime.utcnow()` is deprecated.** It returns a naive value. Use `datetime.now(UTC)`.

---

## Pitfalls
- **Using a match without checking it:** `AttributeError: 'NoneType' object has no attribute 'group'`.
- **`re.match` doesn't check the end.** Use `fullmatch` for validation.
- **`findall` with one group returns only that group**, not the whole match.
- **An unescaped dot** in `r"example.com"` also matches `exampleXcom`.
- **`03/04/2026`** is ambiguous. Always state the format, and prefer ISO.
- **`delta.seconds` is not the whole length.** It ignores the days. Use `total_seconds()`.
- **`from datetime import datetime` vs `import datetime`:** decide on one. Mixing them causes confusing errors.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Find | `re.search` first, `re.findall` all, `re.finditer` with details |
| Check | `re.fullmatch(pattern, text)` |
| Replace | `re.sub(pattern, new, text)` |
| Groups | `(...)` `(?P<name>...)` `m["name"]` `m.groupdict()` |
| Lazy | `.+?` |
| Now | `datetime.now(UTC)` |
| Text → date | `datetime.fromisoformat(s)` `datetime.strptime(s, fmt)` |
| Date → text | `d.isoformat()` `f"{d:%Y-%m-%d}"` |
| Convert zone | `dt.astimezone(ZoneInfo("Asia/Tokyo"))` |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. What does `re.findall(r"a*", "baac")` give? Why the empty strings?
2. What does `re.escape("a.b*c")` give, and when would you need it?
3. What does `date(2026, 2, 29)` do?
4. What does `day.weekday()` give for a Monday: 0 or 1? And `isoweekday()`?
5. What does `date(2026, 12, 27).replace(day=1)` give?

<details><summary>Answers</summary>

1. `['', 'aa', '', '']`. `*` allows zero letters, so it also matches "nothing".
2. `'a\\.b\\*c'`. Use it when user text must be searched literally.
3. `ValueError`. 2026 isn't a leap year.
4. `weekday()` gives 0, `isoweekday()` gives 1.
5. `datetime.date(2026, 12, 1)`, the first day of that month.
</details>

---

## Drills (write every line yourself, no copy-paste)

Create the folder `practice/day10/`. You may type the sample **data** as shown. All the logic is yours.

### Drill 1a: Beginner: `practice/day10/log_fields.py`
**Goal:** pull fields out of log lines with one pattern.
```python
lines = [
    "2026-12-27 10:15:02 ERROR [payments] user=42 took 1350ms",
    "2026-12-27 10:15:09 INFO [auth] user=7 took 85ms",
    "garbage line",
]
```
Print exactly:
```
ERROR  payments  user 42    1350 ms
INFO   auth      user 7       85 ms
No match: 'garbage line'
Average: 717.5 ms
```
**Requirements:** one compiled pattern with named groups for level, service, user and milliseconds.

<details><summary>Hint 1</summary>Build the pattern in pieces in the REPL. Start with only `\[(\w+)\]`, then add the rest bit by bit.</details>
<details><summary>Hint 2</summary>Square brackets are special characters, so they need a backslash.</details>
<details><summary>Hint 3</summary>`search` lets you skip the date completely. Start the pattern at the level. Groups are text, so convert the milliseconds.</details>

### Drill 1b: Beginner: `practice/day10/meeting_times.py`
**Goal:** show one meeting on several clocks.

The meeting is on `2027-01-15` at `09:00` in Tokyo. Print exactly:
```
Tokyo     Fri 15 Jan 2027 09:00
UTC       Fri 15 Jan 2027 00:00
London    Fri 15 Jan 2027 00:00
New York  Thu 14 Jan 2027 19:00
```
**Requirements:** keep the zones in a dict of label → zone name. Loop over it.

<details><summary>Hint 1</summary>The zone names are `Asia/Tokyo`, `UTC`, `Europe/London` and `America/New_York`.</details>
<details><summary>Hint 2</summary>Give the meeting its time zone when you create it, with `tzinfo=`.</details>
<details><summary>Hint 3</summary>One method converts, and one f-string spec formats. Look for the codes for weekday, day, month, year, hour and minute.</details>

### Drill 2: Intermediate: `practice/day10/redact.py`
**Goal:** clean private data out of a text.
```python
text = "Paid with 4111 1111 1111 1234 by ada@example.com on 27/12/2026, refund 03/01/2027"
```
Print exactly:
```
Paid with **** **** **** 1234 by a***@example.com on 2026-12-27, refund 2027-01-03
```
**Requirements:** write three functions, one per rule, each taking and returning a `str`. An impossible date like `99/99/2026` stays unchanged.

<details><summary>Hint 1</summary>All three are `re.sub`. Two of them can use `\1` in the replacement.</details>
<details><summary>Hint 2</summary>For the card: match three blocks of four digits with spaces, and put only the last block in a group.</details>
<details><summary>Hint 3</summary>For dates, pass a function to `sub`. It parses the match with `strptime`, and returns the original text if that raises `ValueError`.</details>

### Drill 3: Advanced: `practice/day10/job_report.py`
**Goal:** work out how long jobs took, across time zones.
```python
LOG = """\
2026-12-27T23:50:00+00:00 START backup
2026-12-28T00:05:30+00:00 END backup
2026-12-28T09:00:00+09:00 START report
2026-12-28T00:02:15+00:00 END report
2026-12-28T01:00:00+00:00 START cleanup
"""
```
Print exactly:
```
backup   0:15:30
report   0:02:15
cleanup  still running
Longest: backup
```
**Requirements:** full type hints, `mypy --strict` clean. A job that ends without starting raises a clear `ValueError`.

<details><summary>Hint 1</summary>`fromisoformat` understands the `+09:00` part, so the results are aware. Subtracting them just works.</details>
<details><summary>Hint 2</summary>Keep a dict of start times and a dict of durations. When a job ends, take its start out of the first dict with `pop`.</details>
<details><summary>Hint 3</summary>Whatever is left in the first dict at the end is still running.</details>

### Expert stretch goals (optional)
1. Write `next_weekday(day, weekday)` that returns the next Monday, Tuesday and so on after a date.
2. Write `humanize(delta)` that turns a `timedelta` into text such as `2 days, 3 hours`.
3. Rewrite the Day 02 log report using one regex. Which version is easier to read?

---

## Self-check (tick honestly before saying "done")
- [ ] I can write a pattern with groups and pull the parts out **without looking at this page**.
- [ ] I always check for `None` before using a match.
- [ ] I can explain greedy vs lazy.
- [ ] I know which one parses: `strftime` or `strptime`.
- [ ] I can explain aware vs naive, and convert between two zones.
- [ ] Drills 1a and 1b done. (Drills 2–3 are a bonus.)

**Next:** [Review 2](review-2-days-01-10.md) before Day 11.
