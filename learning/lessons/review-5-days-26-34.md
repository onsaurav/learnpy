# Review 5: Days 26–34

**Time:** 1 sitting of about 45 min

This review covers logging and settings, Typer and Rich, httpx, Ruff, the uptime project, asyncio, TaskGroup and
the concurrency tools. It comes right before the web API block (Days 35–45), which uses all of them.

**Rules:** no lesson pages, no old code, no AI. `help()` and `dir()` are allowed.

---

## Part 1: Quiz (15 min)

1. What's the one line every module needs for logging?
2. Where does `BaseSettings` look for values, in order of priority?
3. Which Typer feature turns `bool` parameters into `--flag / --no-flag`?
4. Which httpx method turns a 4xx/5xx response into an exception?
5. How do you test an httpx client without the network?
6. What does `ruff rule B006` explain?
7. Why must `evaluate.py` in the uptime project have no I/O?
8. Write the 3 lines to fetch 10 URLs concurrently with one `AsyncClient` and `gather`.
9. What does a `TaskGroup` do when one task raises?
10. How do you limit 100 tasks to 5 at a time?
11. Which tool for: (a) 1000 API calls, (b) resizing 1000 images in pure Python, (c) an old blocking SDK?
12. What must surround process-pool code on Windows?

<details><summary>Answers</summary>

1. `logger = logging.getLogger(__name__)`
2. Arguments → environment variables → `.env` file → defaults.
3. A `bool` parameter with a default becomes a flag automatically.
4. `response.raise_for_status()`
5. `httpx.Client(transport=httpx.MockTransport(handler))`
6. The mutable default argument problem.
7. So it's fast and simple to test, and independent of the network, database and CLI.
8. `async with httpx.AsyncClient() as client:` · `coros = [client.get(u) for u in urls]` · `results = await asyncio.gather(*coros)`
9. Cancels the other tasks, waits for them, then raises an `ExceptionGroup`.
10. `asyncio.Semaphore(5)` with `async with sem:` around the work (or a queue with 5 workers).
11. (a) asyncio, (b) processes, (c) threads / `asyncio.to_thread`.
12. `if __name__ == "__main__":`, and the worker functions at the top level.
</details>

**Score:** 10 or more is solid. For each miss, reread that day's cheat sheet only.

---

## Part 2: Build from a blank file (25 min)
Create `practice/review5/site_sizes.py`. Set a timer.

A Typer CLI: `uv run practice/review5/site_sizes.py URL [URL ...] --limit 3 --timeout 5 --json`
1. Settings (`pydantic-settings`, prefix `SIZES_`) provide the default limit and timeout. Options override them.
2. Fetch all URLs concurrently with `AsyncClient`, a `TaskGroup` and a `Semaphore(limit)`, each request inside `asyncio.timeout`.
3. Log each request at DEBUG and each failure at WARNING (`--verbose` switches DEBUG on).
4. Output: a Rich table (URL, status, size in KB, time in ms), or JSON with `--json`. Exit code 1 if any URL failed.

Got stuck? Write a comment with **what** you couldn't remember, and go on. That's useful information.

---

## Part 3: Weak spots (5 min)
Tell your AI tutor which questions you missed and where you got stuck in Part 2. They go into **Weak Spots** in
`learning/PROGRESS.md` and come back in later warm-ups.

---

## Self-check
- [ ] Quiz done and checked.
- [ ] `site_sizes.py` written from memory and working.
- [ ] Weak spots reported.

**Next:** [Day 35: FastAPI fundamentals](day-35-fastapi-basics.md)
