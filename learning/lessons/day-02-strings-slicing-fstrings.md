# Day 02: Strings, Slicing & f-strings

**Time:** 60–90 min (fine to split: Part A = strings and slicing, Part B = f-strings and bytes)

**Today you will:**
- Take text apart with slicing and string methods.
- Build neat, aligned output with f-strings.
- Learn the difference between text (`str`) and raw data (`bytes`).

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Day 01, answer before opening)
1. Which command opens the REPL with this project's Python?
2. Which tool answers "what can I do with this object?" And "how do I use it?"
3. What is `.venv`, in one sentence?
4. You cloned a project and there is no `.venv`. Which command rebuilds it?
5. In a signature, what does a `/` mean? What does a `*` mean?

<details><summary>Answers</summary>

1. `uv run python`
2. `dir(x)`, then `help(x)`.
3. A private folder per project, holding its own Python and its own packages.
4. `uv sync`
5. Everything before `/` must be passed by position. Everything after `*` must be passed by name.
</details>

---

# PART A: Strings and slicing

## Level 1: Beginner: what a string is

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **String** (`str`) | A piece of text. Written in quotes: `"hi"` or `'hi'`. Both mean the same. |
| **Character** | One item in a string, like `h`. Python has no separate type for it: it's a string of length 1. |
| **Index** | The position of a character. Counting starts at **0**. |
| **Slice** | A part of a string, cut out by position. |
| **Method** | A function that belongs to an object. You call it with a dot: `"hi".upper()`. |
| **Immutable** | Can never be changed after it's created. Strings are immutable. |

### Step 1: Open the REPL and make a string
```powershell
uv run python
```
At the `>>>` prompt, type:
```python
word = "python"
```
✅ Nothing is printed. Assigning a name shows no output. Type `word` and you see `'python'`.

### Step 2: Get single characters
Each character has two positions, one from the front and one from the back:
```
 p   y   t   h   o   n
 0   1   2   3   4   5
-6  -5  -4  -3  -2  -1
```
| Type this | You should see |
|---|---|
| `word[0]` | `'p'` |
| `word[-1]` | `'n'` |
| `len(word)` | `6` |

Now type `word[6]`. ✅ You should see `IndexError: string index out of range`.
There are 6 characters, but the last index is 5.

### Step 3: Cut out a slice
The form is `word[start:stop]`. **`start` is included. `stop` is not.**

| Type this | You should see |
|---|---|
| `word[0:3]` | `'pyt'` |
| `word[:3]` | `'pyt'` |
| `word[3:]` | `'hon'` |
| `word[-2:]` | `'on'` |

Leave out `start` and it means "from the beginning". Leave out `stop` and it means "to the end".

### Step 4: See that strings can't be changed
Type `word[0] = "J"`. ✅ You should see:
```
TypeError: 'str' object does not support item assignment
```
You can't change a string. You make a **new** one instead:

| Type this | You should see |
|---|---|
| `"J" + word[1:]` | `'Jython'` |
| `word` | `'python'` |

`word` is still the same. To keep a new string, give it a name: `word2 = "J" + word[1:]`.

### Step 5: The everyday methods
| Type this | You should see | What it does |
|---|---|---|
| `"  hi  ".strip()` | `'hi'` | Removes spaces at both ends |
| `"Hi".lower()` | `'hi'` | Lower case |
| `"a,b,c".split(",")` | `['a', 'b', 'c']` | Text → list |
| `"-".join(["a", "b"])` | `'a-b'` | List → text |
| `"cat".replace("c", "b")` | `'bat'` | Swaps text |
| `"th" in "python"` | `True` | Is this text inside? |

> 🧠 `join` is called on the **separator**, not on the list. Read `"-".join(items)` as
> "use a dash to join these items".

---

## Level 2: Intermediate: idiomatic text handling

### Slices with a step
The full form is `text[start:stop:step]`.

| Type this | You should see |
|---|---|
| `word[::2]` | `'pto'` |
| `word[::-1]` | `'nohtyp'` |
| `word[2:100]` | `'thon'` |

`[::-1]` reverses. The last row shows that slices never raise `IndexError`. They just stop at the end.

### Choosing the right splitting tool
| Type this | You should see | Use it when |
|---|---|---|
| `"a  b c".split()` | `['a', 'b', 'c']` | Splitting on any whitespace |
| `"k=v=w".split("=", 1)` | `['k', 'v=w']` | You want at most 1 cut |
| `"k=v=w".partition("=")` | `('k', '=', 'v=w')` | You want before / separator / after |
| `"kv".partition("=")` | `('kv', '', '')` | The separator may be missing |
| `"a.b.c".rsplit(".", 1)` | `['a.b', 'c']` | You want to cut from the right |
| `"x\ny".splitlines()` | `['x', 'y']` | Splitting into lines |

`partition` always gives exactly 3 parts, so you can **unpack** it into 3 names safely:
```python
key, sep, value = "color=red".partition("=")
```
Use `_` as the name for a part you don't need: `key, _, value = ...`.

### Removing a word from an end
| Type this | You should see |
|---|---|
| `"test_login".removeprefix("test_")` | `'login'` |
| `"report.csv".removesuffix(".csv")` | `'report'` |
| `"report.csv".removesuffix(".txt")` | `'report.csv'` |

If the word isn't there, you get the text back unchanged. No error.

### Searching and testing
| Type this | You should see |
|---|---|
| `word.startswith("py")` | `True` |
| `"a.png".endswith((".png", ".jpg"))` | `True` |
| `word.find("z")` | `-1` |
| `"banana".count("a")` | `3` |

- `startswith` and `endswith` accept a **tuple** (values in round brackets) to test several options.
- `word.index("z")` raises `ValueError` instead of giving `-1`.
- If you only need yes or no, use `in`.

### Chaining methods
Each method returns a new string, so you can call the next one straight away:
```python
clean = "  Hello World ".strip().lower().replace(" ", "-")
```
✅ `clean` is `'hello-world'`. Read it left to right.

🎉 **Part A done.** Take a break if you want.

---

# PART B: f-strings and bytes

## Level 1: Beginner: put values inside text

### Step 1: Your first f-string
Put `f` before the opening quote. Python replaces each `{...}` with its value.
Create these names first:
```python
name = "Ada"
price = 1234.5
```
| Type this | You should see |
|---|---|
| `f"Hi {name}"` | `'Hi Ada'` |
| `f"{name.upper()}!"` | `'ADA!'` |
| `f"{2 + 3}"` | `'5'` |

Any expression can go inside the braces.

### Step 2: Forget the `f` on purpose
Type `"Hi {name}"`. ✅ You see `'Hi {name}'`. No error, just the wrong text. This is a common slip.

### Step 3: Control how a number looks
After the value, add a colon and a **format spec** (a short code for how to display it).

| Type this | You should see | Meaning |
|---|---|---|
| `f"{price:.2f}"` | `'1234.50'` | 2 decimals |
| `f"{price:,.2f}"` | `'1,234.50'` | Commas and 2 decimals |
| `f"{0.256:.1%}"` | `'25.6%'` | Percent |

### Step 4: Debug with `=`
| Type this | You should see |
|---|---|
| `f"{price=}"` | `'price=1234.5'` |

It prints the name **and** the value, which is handy when something looks wrong.

---

## Level 2: Intermediate: the format spec in full

The parts always come in this order. All are optional:
```
{value:[fill][align][sign][0][width][,][.precision][type]}
```

| Type this | You should see | Meaning |
|---|---|---|
| `f"{name:<6}!"` | `'Ada   !'` | Left, width 6 |
| `f"{name:>6}!"` | `'   Ada!'` | Right, width 6 |
| `f"{name:^7}!"` | `'  Ada  !'` | Centre, width 7 |
| `f"{name:*^7}"` | `'**Ada**'` | Centre, filled with `*` |
| `f"{7:03}"` | `'007'` | Pad with zeros |
| `f"{5:+}"` | `'+5'` | Always show the sign |
| `f"{255:x}"` | `'ff'` | Hexadecimal (base 16) |
| `f"{5:08b}"` | `'00000101'` | Binary (base 2), 8 digits |
| `f"{'python':.3}"` | `'pyt'` | Cut text to 3 characters |

> 🧠 Memory trick: `<`, `>` and `^` point to where the text goes.

**Values from variables.** Specs can contain braces too:
```python
width = 10
f"{name:>{width}}"      # '       Ada'
```

**Real braces.** Double them: `f"{{x}}"` gives `'{x}'`.

**`!r` shows quotes and hidden characters.** This helps you find stray spaces:

| Type this | You should see |
|---|---|
| `f"{'hi ':}"` | `'hi '` |
| `f"{'hi '!r}"` | `"'hi '"` |

### Other kinds of quotes
| Form | Use |
|---|---|
| `"""..."""` | Text over several lines |
| `r"C:\new"` | **Raw** string: backslashes stay as they are. Good for Windows paths and regex (Day 10) |
| `"\n"`, `"\t"` | Newline and tab |
| `("abc" "def")` | Strings side by side are joined: `'abcdef'` |

---

## Level 3: Advanced: text vs bytes

### The idea
- `str` is **text**: a sequence of Unicode characters. Unicode gives every character in every language a number.
- `bytes` is **raw data**: a sequence of numbers from 0 to 255. Files and networks only carry bytes.
- An **encoding** is the rule for converting between them. Use **UTF-8** unless told otherwise.

```
str  --- .encode("utf-8") --->  bytes
str  <-- .decode("utf-8") ----  bytes
```

| Type this | You should see |
|---|---|
| `"hé".encode("utf-8")` | `b'h\xc3\xa9'` |
| `b"h\xc3\xa9".decode("utf-8")` | `'hé'` |
| `len("hé")` | `2` |
| `len("hé".encode("utf-8"))` | `3` |
| `b"hi"[0]` | `104` |
| `"hi" == b"hi"` | `False` |

- `é` is 1 character but 2 bytes, so the lengths differ.
- Indexing `bytes` gives a **number**, not a character.
- `"hi" + b"hi"` raises `TypeError`. Python never mixes them for you.

### When decoding fails
`b"\xff".decode("utf-8")` raises `UnicodeDecodeError`, because `\xff` is never valid UTF-8.
You can choose what happens with `errors=`:

| Type this | You should see |
|---|---|
| `b"a\xffb".decode("utf-8", errors="replace")` | `'a�b'` |
| `b"a\xffb".decode("utf-8", errors="ignore")` | `'ab'` |

Prefer `"replace"` for logs, because you can see something was lost. `"ignore"` hides the problem.

### Characters and their numbers
| Type this | You should see |
|---|---|
| `ord("A")` | `65` |
| `chr(65)` | `'A'` |

### Performance: building long text
Strings are immutable, so `text += part` in a loop may copy everything again each time.
Collect the parts in a list, then call `"".join(parts)` once at the end.

---

## Level 4: Expert: professional notes
- **Comparing without case:** use `casefold()`, not `lower()`. It handles more languages:
  `"Straße".casefold()` gives `'strasse'`.
- **Two strings can look the same but differ.** `é` can be one character, or `e` plus a separate accent mark.
  `unicodedata.normalize("NFC", text)` makes them equal. Do this before comparing user input.
- **`len()` counts code points** (Unicode numbers), not what your eyes see. Some emoji count as several.
- **Decode early, encode late.** Convert bytes to `str` as data enters your program. Use `str` everywhere
  inside. Convert back to bytes only on the way out.
- **Never build SQL with f-strings.** User input could change the query. Use query parameters (Day 37).
- **`str` vs `repr`:** `{x}` uses `str(x)`, meant for people. `{x!r}` uses `repr(x)`, meant for developers.
  You'll write both yourself on Day 19.
- **Your own types can support format specs** through `__format__`. That's how
  `f"{some_date:%Y-%m-%d}"` works (Day 10).

---

## Pitfalls
- **Calling a method and ignoring the result.** `name.upper()` alone changes nothing. Write `name = name.upper()`.
- **`strip("abc")` removes a set of characters, not a word.** `"www.wow.com".lstrip("w.")` gives `'ow.com'`.
  Use `removeprefix` for words. (You met this on Day 01.)
- **`"".split()` gives `[]`, but `"".split(",")` gives `['']`.** An empty line of CSV text is not an empty list.
- **`join` needs strings.** `",".join([1, 2])` raises `TypeError`. Convert first: `",".join(str(n) for n in nums)`.
- **`find` returns `-1` when nothing is found**, and `-1` counts as true in an `if`. Use `in` instead.
- **`str(b"hi")` gives `"b'hi'"`.** That isn't decoding. Use `.decode()`.
- **A normal string with a Windows path:** in `"C:\new"`, the `\n` becomes a newline. Use `r"C:\new"`.
- **Rounding surprises:** `f"{2.675:.2f}"` gives `'2.67'`, because floats can't store 2.675 exactly.
  For money, professionals use `decimal.Decimal`.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Slicing | `s[a:b]` `s[:n]` `s[n:]` `s[-n:]` `s[::-1]` (stop is not included) |
| Clean | `strip` `lstrip` `rstrip` `removeprefix` `removesuffix` `replace` |
| Cut and join | `split(sep, maxsplit)` `rsplit` `partition` `splitlines` `sep.join(items)` |
| Test and find | `in` `startswith` `endswith` `find` `count` `isdigit` |
| Case | `lower` `upper` `title` `casefold` |
| Format spec | `:.2f` `:,.2f` `:.1%` `:<10` `:>10` `:^10` `:03` |
| f-string extras | `{x=}` `{x!r}` `{{` `}}` `{x:>{width}}` |
| Bytes | `text.encode("utf-8")` → bytes, `data.decode("utf-8")` → text |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. Which method pads a number string with zeros, turning `"7"` into `"007"`?
2. What do `"ab" * 3` and `"-" * 20` give?
3. What does `"hello world".title()` give? Now try `"it's".title()`. What's odd?
4. How do `"a-b-c".partition("-")` and `"a-b-c".rpartition("-")` differ?
5. What does `f"{1234567:_}"` give?
6. What is `word[10:]` when `word = "python"`? And `word[10]`?

<details><summary>Answers</summary>

1. `"7".zfill(3)`
2. `'ababab'`, and a line of 20 dashes. Handy for printing separators.
3. `'Hello World'`, but `"It'S"`. `title()` starts a new word after any non-letter.
4. `('a', '-', 'b-c')` cuts at the first dash. `('a-b', '-', 'c')` cuts at the last.
5. `'1_234_567'`
6. `''` (slices are forgiving), and `IndexError` (indexing is strict).
</details>

---

## Drills (write every line yourself, no copy-paste)

Create the folder `practice/day02/` and put your files there.

You may type the sample **data** exactly as shown. All the logic is yours.

### Drill 1: Beginner: `practice/day02/clean_contact.py`
**Goal:** turn one messy line of contact data into clean output.

Start with this data:
```python
raw = "  ada LOVELACE ; Ada.Lovelace@Example.COM ;  london "
```
Print exactly:
```
Name:     Ada Lovelace
Initials: AL
Email:    ada.lovelace@example.com
Domain:   example.com
City:     London
```
**Requirements:**
1. Get every value from `raw`. Don't type the answers in.
2. Use f-strings for the output.
3. No stray spaces. Check your values with `!r` if unsure.

Run it with `uv run practice/day02/clean_contact.py`.

<details><summary>Hint 1</summary>Work in two stages: first cut the line into 3 pieces, then clean each piece on its own.</details>
<details><summary>Hint 2</summary>The pieces are separated by `;`. Each piece still has spaces at its ends. Look at the "everyday methods" table for both jobs.</details>
<details><summary>Hint 3</summary>The domain is whatever comes after `@`, so `partition` fits. For the initials, split the clean name into words and take index `0` of each.</details>

### Drill 2: Intermediate: `practice/day02/receipt.py`
**Goal:** print an aligned receipt.

Start with this data:
```python
lines = ["Notebook|3|4.5", "Mechanical pencil|2|12", "Laptop|1|1249.99"]
```
Print exactly:
```
Item             Qty     Price     Total
----------------------------------------
Notebook           3      4.50     13.50
Mechanical penc…   2     12.00     24.00
Laptop             1  1,249.99  1,249.99
----------------------------------------
Subtotal                        1,287.49
Tax (8.0%)                        103.00
TOTAL                           1,390.49
```
**Requirements:**
1. The columns are 16, 4, 10 and 10 characters wide, 40 in total.
2. Write a function `shorten(text: str, width: int) -> str`. If the text is too long, it cuts it and ends
   with `…`, so the result is exactly `width` characters. Otherwise it returns the text unchanged.
3. Keep the tax rate in one variable, `0.08`. The `8.0%` label must be made from it.
4. Put the main code under `if __name__ == "__main__":`.

<details><summary>Hint 1</summary>After splitting, every piece is still text. Convert with `int(...)` and `float(...)` before you multiply.</details>
<details><summary>Hint 2</summary>Text goes left (`<`), numbers go right (`>`). You can combine width, comma and decimals in one spec. Check the order in "the format spec in full".</details>
<details><summary>Hint 3</summary>In `shorten`, the `…` takes up one character. So how many characters of the original text can you keep? For the bottom lines, use two columns that add up to 40.</details>

### Drill 3: Advanced: `practice/day02/log_report.py`
**Goal:** read raw log data as bytes, hide email addresses, and survive bad input.

Start with this data:
```python
RAW_LINES = [
    b"2026-12-27T10:15:02 ERROR [payments] Card declined for ada@example.com",
    b"2026-12-27T10:15:09 INFO [auth] Login ok: zo\xc3\xab@example.com",
    b"2026-12-27T10:16:44 WARNING [payments] Slow reply \xff 2350ms",
    b"broken line",
]
```
Print exactly:
```
10:15:02  ERROR    payments  Card declined for a***@example.com
10:15:09  INFO     auth      Login ok: z***@example.com
10:16:44  WARNING  payments  Slow reply � 2350ms
Skipped: 'broken line'
```
**Requirements:**
1. Write `mask_email(word: str) -> str`. It keeps the first character and the domain.
   A word without `@` comes back unchanged.
2. Bad bytes must not crash the program, and the reader must be able to see that something was lost.
3. A line that doesn't have all 4 parts is reported as skipped, with quotes around it.
4. Don't use `re` (regular expressions). That's Day 10.
5. `uv run ruff check practice/day02` and `uv run mypy --strict practice/day02/log_report.py` report no problems.

<details><summary>Hint 1</summary>Decode first, then work only with `str`. Look at the `errors=` table in Level 3.</details>
<details><summary>Hint 2</summary>The message contains spaces, so you can't split on every space. `split` has a second argument that limits the number of cuts. Then check how many pieces you got.</details>
<details><summary>Hint 3</summary>Break the message into words, mask each word, then join them again. For the quotes on the skipped line, use the f-string extra that shows `repr`.</details>

### Expert stretch goals (optional)
1. Write `is_palindrome(text: str) -> bool` that ignores case, spaces and punctuation.
   Test it with `"A man, a plan, a canal: Panama"`.
2. Write `hexdump(data: bytes) -> str` that shows 16 bytes per row: the position, the hex values, and the
   readable characters (with `.` for the rest).
3. Make Drill 2 work out the width of the item column from the longest name, using a nested `{width}`.

---

## Self-check (tick honestly before saying "done")
- [ ] I can say what `word[1:4]` includes and what it leaves out.
- [ ] I can explain why `name.upper()` alone doesn't change `name`.
- [ ] I can use `split`, `join` and `partition` **without looking at this page**.
- [ ] I can write an f-string with commas, 2 decimals and right alignment from memory.
- [ ] I can explain `str` vs `bytes`, and which way `encode` and `decode` go.
- [ ] Drill 1 done. (Drills 2–3 are a bonus. It's okay to finish them tomorrow.)
