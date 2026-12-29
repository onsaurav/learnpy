# Phase 1 Practice Files: Days 01–16

Every drill file for Phase 1, in the order you'll do them. All files already exist (empty) under
[`practice/`](../practice/). Open the lesson, read the drill, then write the code in the file shown.

**Tick a box** (`[ ]` → `[x]`) when that drill runs and you wrote it yourself.
Drill 1 alone is enough to finish a day. Drills 2 and 3 are a bonus.

## How to run a file
From the project folder `D:\workspace\practice\Python\learnpy`:
```powershell
uv run practice/day02/receipt.py          # run one drill
uv run ruff check practice/day02          # style check for a whole day
uv run mypy --strict practice/day02       # type check for a whole day
```
Exceptions: **Day 15** is run as a package (`cd practice/day15` then `uv run python -m shop`), and
**Day 16** is run from its own folder (`cd practice/day16` then `uv run logstat.py app.log`).

---

## Day 01: Setup, uv & the REPL · [lesson](lessons/day-01-setup-uv-repl.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [~] | 1 | [`practice/day01/env_check.py`](../practice/day01/env_check.py) | Show the Python version, executable, and whether you're in a venv |
| [~] | 2 | [`practice/day01/explore.py`](../practice/day01/explore.py) | List the public methods of built-in types |
| [~] | 3 | same file, `explore.py` | Methods list and tuple share; first doc line of each dict method |

`[~]` = reference solution written by the tutor. Rewrite Drill 1 from memory to make it `[x]`.

## Day 02: Strings, slicing & f-strings · [lesson](lessons/day-02-strings-slicing-fstrings.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day02/clean_contact.py`](../practice/day02/clean_contact.py) | Turn one messy contact line into clean output |
| [ ] | 2 | [`practice/day02/receipt.py`](../practice/day02/receipt.py) | Print an aligned receipt |
| [ ] | 3 | [`practice/day02/log_report.py`](../practice/day02/log_report.py) | Read raw log bytes, hide emails, survive bad input |

## Day 03: Lists, tuples & unpacking · [lesson](lessons/day-03-lists-tuples.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day03/leaderboard.py`](../practice/day03/leaderboard.py) | Rank players by score |
| [ ] | 2 | [`practice/day03/playlist.py`](../practice/day03/playlist.py) | Three functions that return a new list and never change their input |
| [ ] | 3 | [`practice/day03/board.py`](../practice/day03/board.py) | A 3×3 game board with undo |

## Day 04: Dicts & sets · [lesson](lessons/day-04-dicts-sets.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day04/stock_diff.py`](../practice/day04/stock_diff.py) | Compare two stock lists |
| [ ] | 2 | [`practice/day04/group_orders.py`](../practice/day04/group_orders.py) | Total up orders per customer and item |
| [ ] | 3 | [`practice/day04/settings_merge.py`](../practice/day04/settings_merge.py) | Merge nested settings, where `\|` isn't enough |

## Day 05: Loops & truthiness · [lesson](lessons/day-05-loops-truthiness.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day05/order_check.py`](../practice/day05/order_check.py) | Find problems in `name,quantity,price` order lines |
| [ ] | 2 | [`practice/day05/sensors.py`](../practice/day05/sensors.py) | Compare two sets of readings |
| [ ] | 3 | [`practice/day05/seats.py`](../practice/day05/seats.py) | Find free seats next to each other |

## Day 06: Comprehensions · [lesson](lessons/day-06-comprehensions.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day06/sales_summary.py`](../practice/day06/sales_summary.py) | Summarise sales with comprehensions |
| [ ] | 2 | [`practice/day06/table_tools.py`](../practice/day06/table_tools.py) | Work with rows and columns |
| [ ] | 3 | [`practice/day06/word_index.py`](../practice/day06/word_index.py) | A search index: which files contain each word? |

## Review 1: Days 01–06 · [lesson](lessons/review-1-days-01-06.md)
| ✓ | Task | File | Goal |
|---|---|---|---|
| [ ] | Rewrite | `practice/review1/<drill name>.py` (you create it) | Redo one Drill 1 from Day 02, 04 or 05 from a blank file |

## Day 07: Functions · [lesson](lessons/day-07-functions.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day07/price.py`](../practice/day07/price.py) | A price calculator with safe options |
| [ ] | 2 | [`practice/day07/invoice.py`](../practice/day07/invoice.py) | Accept any number of amounts and any named fees |
| [ ] | 3 | [`practice/day07/text_pipeline.py`](../practice/day07/text_pipeline.py) | Build one function out of several |

## Day 08: Exceptions · [lesson](lessons/day-08-exceptions.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day08/ages.py`](../practice/day08/ages.py) | Turn text into ages, with clear errors |
| [ ] | 2 | [`practice/day08/settings.py`](../practice/day08/settings.py) | A settings parser with its own error family |
| [ ] | 3 | [`practice/day08/batch_errors.py`](../practice/day08/batch_errors.py) | Report every bad row, not only the first |

## Day 09: Files, JSON & CSV · [lesson](lessons/day-09-files-json-csv.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day09/expenses.py`](../practice/day09/expenses.py) + data [`practice/day09/data/expenses.csv`](../practice/day09/data/expenses.csv) | Turn a CSV of expenses into a JSON summary |
| [ ] | 2 | [`practice/day09/folder_report.py`](../practice/day09/folder_report.py) | Report which file types a folder contains |
| [ ] | 3 | [`practice/day09/notes_store.py`](../practice/day09/notes_store.py) | A small store that never loses data |

Type the CSV lines from the lesson into `expenses.csv` yourself. `data/summary.json` is created by your script.

## Day 10: Regex & dates · [lesson](lessons/day-10-regex-datetime.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1a | [`practice/day10/log_fields.py`](../practice/day10/log_fields.py) | Pull fields out of log lines with one pattern |
| [ ] | 1b | [`practice/day10/meeting_times.py`](../practice/day10/meeting_times.py) | Show one meeting on several clocks |
| [ ] | 2 | [`practice/day10/redact.py`](../practice/day10/redact.py) | Clean private data out of a text |
| [ ] | 3 | [`practice/day10/job_report.py`](../practice/day10/job_report.py) | How long jobs took, across time zones |

## Review 2: Days 01–10 · [lesson](lessons/review-2-days-01-10.md)
| ✓ | Task | File | Goal |
|---|---|---|---|
| [ ] | Build | [`practice/review2/word_report.py`](../practice/review2/word_report.py) | Word report from a text file: regex, dict, JSON, friendly error |

## Day 11: collections · [lesson](lessons/day-11-collections.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day11/log_counts.py`](../practice/day11/log_counts.py) | Count and group log events |
| [ ] | 2 | [`practice/day11/spikes.py`](../practice/day11/spikes.py) | A moving average that spots sudden jumps |
| [ ] | 3 | [`practice/day11/warehouse.py`](../practice/day11/warehouse.py) | Ship orders from limited stock |

## Day 12: Iterators & generators · [lesson](lessons/day-12-iterators-generators.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day12/log_stream.py`](../practice/day12/log_stream.py) | Stream error messages lazily, and prove it's lazy |
| [ ] | 2 | [`practice/day12/big_log.py`](../practice/day12/big_log.py) | Process a million log lines in almost no memory |
| [ ] | 3 | [`practice/day12/pages.py`](../practice/day12/pages.py) | Hide page-by-page results behind one simple loop |

## Day 13: Context managers · [lesson](lessons/day-13-context-managers.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day13/timer.py`](../practice/day13/timer.py) | A timer you can put around any code |
| [ ] | 2 | [`practice/day13/override.py`](../practice/day13/override.py) | Change settings for a moment, then put them back |
| [ ] | 3 | [`practice/day13/transaction.py`](../practice/day13/transaction.py) | All changes, or none |

## Day 14: Closures & decorators · [lesson](lessons/day-14-closures-decorators.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day14/log_calls.py`](../practice/day14/log_calls.py) | A decorator that shows each call and its result |
| [ ] | 2 | [`practice/day14/retry.py`](../practice/day14/retry.py) | Try again when something fails for a moment |
| [ ] | 3 | [`practice/day14/commands.py`](../practice/day14/commands.py) | A command system where a decorator registers each command |

## Day 15: Modules & packages · [lesson](lessons/day-15-modules-packages.md)
| ✓ | Drill | Files | Goal |
|---|---|---|---|
| [ ] | 1 | `practice/day15/shop/`: [`__init__.py`](../practice/day15/shop/__init__.py), [`pricing.py`](../practice/day15/shop/pricing.py), [`report.py`](../practice/day15/shop/report.py), [`__main__.py`](../practice/day15/shop/__main__.py) | A package made of small modules |
| [ ] | 2 | same `shop/` package | A front door (`__all__`), a self-test, command-line prices |
| [ ] | 3 | `practice/day15/school/`: [`students.py`](../practice/day15/school/students.py), [`courses.py`](../practice/day15/school/courses.py), [`NOTES.md`](../practice/day15/school/NOTES.md) + one module you add | Create a circular import, understand it, remove it |

## Review 3: Days 01–15 · [lesson](lessons/review-3-days-01-15.md)
| ✓ | Task | File | Goal |
|---|---|---|---|
| [ ] | From memory | [`practice/review3/from_memory.py`](../practice/review3/from_memory.py) | A generator, a context manager and a decorator, used together |

## Day 16: Checkpoint, a zero-search CLI · [lesson](lessons/day-16-checkpoint-cli.md)
One project built in 4 stages. Every stage goes in the same file.
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day16/logstat.py`](../practice/day16/logstat.py) + data [`practice/day16/app.log`](../practice/day16/app.log) | Stage 1: count the log levels |
| [ ] | 2 | same file | Stages 2–3: options and errors |
| [ ] | 3 | same file | Stage 4: JSON output and a time range |

Type the log lines from the lesson into `app.log` yourself.

---

**Totals:** 16 days · 49 drills + 3 review tasks · Drill 1s only (the minimum): 17 files.
