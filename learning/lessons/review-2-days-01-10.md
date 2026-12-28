# Review 2: Days 01–10

**Time:** 1 sitting of about 45 min

| Part | Time |
|---|---|
| Quiz | 10 min |
| Build from a blank file | 30 min |
| Weak spots | 5 min |

---

## Part 1: Quiz (10 min)
Write your answers down **before** you open any of them. Don't use the REPL.

1. Why is `def f(items=[])` a bug, and what is the fix?
2. In a definition, what does `**options` collect? Into what type?
3. In `try`/`except`/`else`/`finally`, when does `else` run?
4. What does `raise ConfigError("...") from error` add?
5. How do you build a path to a file that sits next to your script?
6. What is the difference between `json.dump` and `json.dumps`?
7. What does `re.findall(r"<.+?>", "<a><b>")` give? And without the `?`?
8. Which one parses text into a date: `strftime` or `strptime`?
9. What does `[w for w in words if w]` do?
10. Which of these are falsy: `"0"`, `0`, `[]`, `" "`, `None`?

<details><summary>Answers</summary>

1. The list is created once and shared by every call. Use `None`, and create the list inside.
2. Extra named arguments, into a dict.
3. When the `try` block raised no error.
4. It keeps the original error as the cause, so the traceback shows both.
5. `Path(__file__).parent / "name.csv"`
6. `dump` writes to an open file. `dumps` returns a string.
7. `['<a>', '<b>']`. Without `?`: `['<a><b>']`.
8. `strptime`. The **p** stands for parse.
9. Keeps only the truthy (here: non-empty) words.
10. `0`, `[]` and `None`.
</details>

**Score:** 8 or more is solid. For each miss, reread that day's cheat sheet only.

---

## Part 2: Build from a blank file (30 min)
**Goal:** a small word report. Set a timer. Use only `help()` and `dir()`.

Create `practice/review2/word_report.py`:
1. Read a text file whose path is stored in a constant. One of your lesson files works well.
2. Pull out all words with a regex, in lower case.
3. Count them with a dict.
4. Write `report.json` with the total number of words, the number of different words, and the 10 most common words.
5. If the file is missing, print one friendly line instead of a traceback.

The JSON has this shape (your numbers will differ):
```
{
  "total": 1840,
  "different": 512,
  "top": {"the": 96, "a": 71}
}
```

<details><summary>Hint</summary>To find the top 10, sort the dict's items by their count, highest first, then slice. `dict(...)` turns pairs back into a dict.</details>

When the timer ends, stop, even if it isn't finished. Say "review" and show what you have.

---

## Part 3: Weak spots (5 min)
1. Read the Weak spots list in [PROGRESS.md](../PROGRESS.md).
2. Tell your tutor your quiz score and what you had to look up in Part 2. That's the most honest list of what to practise.

---

## Self-check
- [ ] I did the quiz without the REPL.
- [ ] I built something in 30 minutes without a browser.
- [ ] My tutor knows what I had to look up.

**Next:** Day 11, `collections`.
