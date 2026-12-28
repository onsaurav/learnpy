# Review 1: Days 01–06

**Time:** 1 sitting of about 45 min

| Part | Time |
|---|---|
| Quiz | 15 min |
| Rewrite from a blank file | 20 min |
| Weak spots | 10 min |

Nothing new today. Pulling old knowledge out of your head is what makes it stay.

---

## Part 1: Quiz (15 min)
Write your answers down **before** you open any of them. Don't use the REPL.

1. What does `"python"[-3:]` give?
2. What is the difference between `sorted(items)` and `items.sort()`?
3. What does `"a=b=c".partition("=")` give?
4. Write an f-string that shows `1234.5` as `1,234.50`.
5. What does `a = [1]; b = a; b.append(2)` do to `a`?
6. Which of these can be a dict key: `(1, 2)`, `[1, 2]`, `"x"`, `None`?
7. What does `{"a": 1} | {"a": 2}` give?
8. What does `[n if n > 1 else 0 for n in [1, 2]]` give?
9. When does the `else` of a `for` loop run?
10. Which way does `encode` go: text to bytes, or bytes to text?

<details><summary>Answers</summary>

1. `'hon'`
2. `sorted` returns a new list. `sort` changes the list and returns `None`.
3. `('a', '=', 'b=c')`
4. `f"{1234.5:,.2f}"`
5. `a` becomes `[1, 2]`. Both names point to one list.
6. All except `[1, 2]`. Lists aren't hashable.
7. `{'a': 2}`. The right side wins.
8. `[0, 2]`
9. When the loop finishes without `break`.
10. Text to bytes. `decode` goes back.
</details>

**Score:** 8 or more is solid. For each miss, reread that day's cheat sheet only.

---

## Part 2: Rewrite from a blank file (20 min)
Pick **one**, ideally the one you found hardest:
- Day 02 Drill 1 (`clean_contact.py`)
- Day 04 Drill 1 (`stock_diff.py`)
- Day 05 Drill 1 (`order_check.py`)

1. Create `practice/review1/` and an empty file.
2. Read only the drill's goal and sample output.
3. Write it without opening your old solution.
4. When it runs, compare the two. Which is better, and why?

---

## Part 3: Weak spots (10 min)
1. Open [PROGRESS.md](../PROGRESS.md) and read the Weak spots list.
2. For each one, write a tiny example in the REPL from memory.
3. Tell your tutor your quiz score and which questions you missed, so they come back in later warm-ups.

---

## Self-check
- [ ] I did the quiz without the REPL.
- [ ] I rewrote one drill without looking at my old code.
- [ ] My tutor knows which questions I missed.

**Next:** Day 07, functions and signatures.
