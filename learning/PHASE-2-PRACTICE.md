# Phase 2 Practice Files: Days 17–31

Every drill file for Phase 2, in the order you'll do them. All files already exist (empty) under
[`practice/`](../practice/), except files that a tool or your program creates (named in the notes).
Open the lesson, read the drill, then write the code in the file shown. The schedule is in [PHASE-2-PLAN.md](PHASE-2-PLAN.md).

**Tick a box** (`[ ]` → `[x]`) when that drill runs and you wrote it yourself.
Drill 1 alone is enough to finish a day. Drills 2 and 3 are a bonus.

## How to run things
From the project folder `D:\workspace\practice\Python\learnpy`:
```powershell
uv run practice/day17/bank_account.py     # run one drill
uv run pytest practice/day24               # run a day's tests
uv run ruff check practice/day17           # style check for a whole day
uv run mypy --strict practice/day17        # type check for a whole day
```
Exception: the **uptime** project (Days 30–31) runs from its own folder: `cd practice/uptime` then `uv run pytest` / `uv run python -m uptime`.

> ⚠️ At the project root, always give pytest a folder (`uv run pytest practice/day24`). A bare `uv run pytest` there collects **every** practice folder, and files with the same name in different projects (e.g. two `test_models.py`) clash with an "import file mismatch" error.

---

## Day 17: Classes, `self`, `@property`, inheritance · [lesson](lessons/day-17-classes-properties.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day17/bank_account.py`](../practice/day17/bank_account.py) | An account that can never go below zero |
| [ ] | 2 | [`practice/day17/shapes.py`](../practice/day17/shapes.py) | A family of classes sharing one parent |
| [ ] | 3 | [`practice/day17/subscription.py`](../practice/day17/subscription.py) | A subscription with computed status |

## Day 18: Dataclasses · [lesson](lessons/day-18-dataclasses.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day18/contacts.py`](../practice/day18/contacts.py) | A contact book with dataclasses |
| [ ] | 2 | [`practice/day18/cart.py`](../practice/day18/cart.py) | A shopping cart that protects itself |
| [ ] | 3 | [`practice/day18/inventory.py`](../practice/day18/inventory.py) | Sortable, comparable value objects (creates `inventory.json` itself) |

## Day 19: The data model (dunder methods) · [lesson](lessons/day-19-dunder-methods.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day19/vector.py`](../practice/day19/vector.py) | A 2D vector that behaves like a number |
| [ ] | 2 | [`practice/day19/task_queue.py`](../practice/day19/task_queue.py) | A container that works with normal syntax |
| [ ] | 3 | [`practice/day19/version.py`](../practice/day19/version.py) | A version number you can sort, compare, hash |

## Day 20: Type hints and mypy · [lesson](lessons/day-20-type-hints.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day20/annotate.py`](../practice/day20/annotate.py) | Hint untyped code until `mypy --strict` passes |
| [ ] | 2 | [`practice/day20/cache.py`](../practice/day20/cache.py) | A generic cache mypy fully understands |
| [ ] | 3 | [`practice/day20/typed_events.py`](../practice/day20/typed_events.py) | A typed event system |

Lesson demo file: [`practice/day20/hints_demo.py`](../practice/day20/hints_demo.py).

## Day 21: Protocols, ABCs, composition · [lesson](lessons/day-21-protocols-abcs.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day21/notifier.py`](../practice/day21/notifier.py) | Send messages through any channel |
| [ ] | 2 | [`practice/day21/storage.py`](../practice/day21/storage.py) | One service, two interchangeable backends |
| [ ] | 3 | [`practice/day21/report_exporter.py`](../practice/day21/report_exporter.py) | An ABC with shared logic + a Protocol input |

## Day 22: Enums, `Literal`, `match` · [lesson](lessons/day-22-enums-match.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day22/order_status.py`](../practice/day22/order_status.py) | An order state machine with an enum |
| [ ] | 2 | [`practice/day22/text_adventure.py`](../practice/day22/text_adventure.py) | A command parser with sequence patterns |
| [ ] | 3 | [`practice/day22/dispatcher.py`](../practice/day22/dispatcher.py) | Route and validate 5 JSON event shapes |

## Day 23: Pydantic v2 · [lesson](lessons/day-23-pydantic.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day23/user_model.py`](../practice/day23/user_model.py) | Validate sign-up data, friendly errors |
| [ ] | 2 | [`practice/day23/webhook.py`](../practice/day23/webhook.py) | Parse a nested webhook payload from JSON |
| [ ] | 3 | [`practice/day23/config_io.py`](../practice/day23/config_io.py) | A settings file that round-trips safely |

Setup: `uv add pydantic`.

## Day 24: pytest basics · [lesson](lessons/day-24-pytest-basics.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day24/calc.py`](../practice/day24/calc.py) + [`practice/day24/test_calc.py`](../practice/day24/test_calc.py) | Test a calculator, including its errors |
| [ ] | 2 | [`practice/day24/password_rules.py`](../practice/day24/password_rules.py) + [`practice/day24/test_password_rules.py`](../practice/day24/test_password_rules.py) | Test a validator that explains why |
| [ ] | 3 | [`practice/day24/bank.py`](../practice/day24/bank.py) + [`practice/day24/test_bank.py`](../practice/day24/test_bank.py) | Test a small domain model thoroughly |

Lesson demo: [`practice/day24/demo/prices.py`](../practice/day24/demo/prices.py) + [`practice/day24/demo/test_prices.py`](../practice/day24/demo/test_prices.py).

## Day 25: Fixtures, parametrize, mocking · [lesson](lessons/day-25-pytest-fixtures-mocking.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day25/shipping.py`](../practice/day25/shipping.py) + [`practice/day25/test_shipping.py`](../practice/day25/test_shipping.py) | One parametrized test for a rule table |
| [ ] | 2 | [`practice/day25/notes_repo.py`](../practice/day25/notes_repo.py) + [`practice/day25/test_notes_repo.py`](../practice/day25/test_notes_repo.py) + [`practice/day25/conftest.py`](../practice/day25/conftest.py) | Test a file repository with fixtures |
| [ ] | 3 | [`practice/day25/weather_service.py`](../practice/day25/weather_service.py) + [`practice/day25/test_weather_service.py`](../practice/day25/test_weather_service.py) | Test without network or clock |

## Review 4: Days 17–25 · [lesson](lessons/review-4-days-17-25.md)
| ✓ | Task | File | Goal |
|---|---|---|---|
| [ ] | From memory | [`practice/review4/library.py`](../practice/review4/library.py) + [`practice/review4/test_library.py`](../practice/review4/test_library.py) | From a blank file: enum, frozen dataclass, container, Protocol, `match`, tests |

## Day 26: Logging and typed settings · [lesson](lessons/day-26-logging-settings.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day26/log_setup.py`](../practice/day26/log_setup.py) | Replace prints with logging |
| [ ] | 2 | [`practice/day26/settings.py`](../practice/day26/settings.py) + [`practice/day26/.env`](../practice/day26/.env) + [`practice/day26/.env.example`](../practice/day26/.env.example) | Typed settings with a secret |
| [ ] | 3 | [`practice/day26/app_logging.py`](../practice/day26/app_logging.py) + [`practice/day26/test_app_logging.py`](../practice/day26/test_app_logging.py) | Production-style logging (writes to `logs/`) |

Setup: `uv add pydantic-settings`. `.env` is git-ignored; `.env.example` is committed.

## Day 27: Typer and Rich · [lesson](lessons/day-27-typer-rich.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day27/convert.py`](../practice/day27/convert.py) | A unit converter CLI |
| [ ] | 2 | [`practice/day27/snippets.py`](../practice/day27/snippets.py) | A snippet manager stored in JSON (creates `snippets.json`) |
| [ ] | 3 | [`practice/day27/test_snippets.py`](../practice/day27/test_snippets.py) | Test the CLI without touching real data |

Setup: `uv add typer`. Lesson demo: [`practice/day27/demo/hello.py`](../practice/day27/demo/hello.py).

## Day 28: httpx · [lesson](lessons/day-28-httpx.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day28/fetch_weather.py`](../practice/day28/fetch_weather.py) | Current weather for three cities |
| [ ] | 2 | [`practice/day28/weather_client.py`](../practice/day28/weather_client.py) | A typed client with error handling |
| [ ] | 3 | [`practice/day28/test_weather_client.py`](../practice/day28/test_weather_client.py) | Test the client fully offline |

Setup: `uv add httpx`.

## Day 29: Ruff · [lesson](lessons/day-29-ruff.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day29/messy.py`](../practice/day29/messy.py) | Type the bad input from the lesson, fix all 16 findings by hand |
| [ ] | 2 | [`practice/day29/FINDINGS.md`](../practice/day29/FINDINGS.md) | Find your own habits in Days 01–28 |
| [ ] | 3 | [`practice/day29/check.ps1`](../practice/day29/check.ps1) | One command that checks everything |

## Day 30: Uptime monitor, part 1 · [lesson](lessons/day-30-uptime-domain.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/uptime/uptime/models.py`](../practice/uptime/uptime/models.py) + [`practice/uptime/tests/test_models.py`](../practice/uptime/tests/test_models.py) | Validated domain models |
| [ ] | 2 | [`practice/uptime/uptime/evaluate.py`](../practice/uptime/uptime/evaluate.py) + [`practice/uptime/uptime/protocols.py`](../practice/uptime/uptime/protocols.py) + [`practice/uptime/tests/test_evaluate.py`](../practice/uptime/tests/test_evaluate.py) | Status rules as pure functions |
| [ ] | 3 | [`practice/uptime/uptime/config.py`](../practice/uptime/uptime/config.py) + [`practice/uptime/tests/test_config.py`](../practice/uptime/tests/test_config.py) + [`practice/uptime/sites.json`](../practice/uptime/sites.json) | Safe config loading, 100% coverage |

Project root: [`practice/uptime/`](../practice/uptime/) (with [`practice/uptime/conftest.py`](../practice/uptime/conftest.py) and [`practice/uptime/uptime/__init__.py`](../practice/uptime/uptime/__init__.py)). Setup: `uv add --dev pytest-cov`.

## Day 31: Uptime monitor, part 2 · [lesson](lessons/day-31-uptime-integration.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/uptime/uptime/checker.py`](../practice/uptime/uptime/checker.py) + [`practice/uptime/tests/test_checker.py`](../practice/uptime/tests/test_checker.py) | A real HTTP checker that never crashes |
| [ ] | 2 | [`practice/uptime/uptime/storage.py`](../practice/uptime/uptime/storage.py) + [`practice/uptime/tests/test_storage.py`](../practice/uptime/tests/test_storage.py) | A SQLite history store |
| [ ] | 3 | [`practice/uptime/uptime/cli.py`](../practice/uptime/uptime/cli.py) + [`practice/uptime/uptime/__main__.py`](../practice/uptime/uptime/__main__.py) + [`practice/uptime/tests/test_cli.py`](../practice/uptime/tests/test_cli.py) | The finished tool + full quality gate |

---

**Totals:** 46 drills and tasks to tick.
