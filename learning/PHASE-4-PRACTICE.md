# Phase 4 Practice Files: Days 47–60

Every drill file for Phase 4, in the order you'll do them. All files already exist (empty) under
[`practice/`](../practice/), except files that a tool or your program creates (named in the notes).
Open the lesson, read the drill, then write the code in the file shown. The schedule is in [PHASE-4-PLAN.md](PHASE-4-PLAN.md).

**Tick a box** (`[ ]` → `[x]`) when that drill runs and you wrote it yourself.
Drill 1 alone is enough to finish a day. Drills 2 and 3 are a bonus.

## How to run things
The **capstone** runs from its own folder:
```powershell
cd practice/capstone
uv run fastapi dev src/taskhook/main.py
uv run pytest
uv run ruff check .; uv run mypy --strict src tests
```
Single-topic days (53–57) run from the project folder: `uv run pytest practice/day56`, `uv run practice/day55/timeit_lab.py`.

> ⚠️ At the project root, always give pytest a folder (`uv run pytest practice/day24`). A bare `uv run pytest` there collects **every** practice folder, and files with the same name in different projects (e.g. two `test_models.py`) clash with an "import file mismatch" error.

---

## Day 47: Capstone: models and first migration · [lesson](lessons/day-47-capstone-models.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/capstone/src/taskhook/models.py`](../practice/capstone/src/taskhook/models.py) | Four models with relationships |
| [ ] | 2 | [`practice/capstone/src/taskhook/db.py`](../practice/capstone/src/taskhook/db.py) | Constraints, async DB, first migration |
| [ ] | 3 | [`practice/capstone/tests/unit/test_models.py`](../practice/capstone/tests/unit/test_models.py) | Model and migration tests |

## Day 48: Capstone: schemas and repositories · [lesson](lessons/day-48-capstone-repositories.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/capstone/src/taskhook/schemas.py`](../practice/capstone/src/taskhook/schemas.py) + [`practice/capstone/tests/unit/test_schemas.py`](../practice/capstone/tests/unit/test_schemas.py) | The API contract |
| [ ] | 2 | [`practice/capstone/src/taskhook/repositories.py`](../practice/capstone/src/taskhook/repositories.py) | Async repositories behind Protocols |
| [ ] | 3 | [`practice/capstone/tests/integration/test_repositories.py`](../practice/capstone/tests/integration/test_repositories.py) + [`practice/capstone/tests/fakes.py`](../practice/capstone/tests/fakes.py) | Repository tests + in-memory fakes |

## Day 49: Capstone: services · [lesson](lessons/day-49-capstone-services.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/capstone/src/taskhook/errors.py`](../practice/capstone/src/taskhook/errors.py) | The domain error hierarchy |
| [ ] | 2 | [`practice/capstone/src/taskhook/services.py`](../practice/capstone/src/taskhook/services.py) | All business rules |
| [ ] | 3 | [`practice/capstone/tests/unit/test_services.py`](../practice/capstone/tests/unit/test_services.py) | 20+ fast unit tests |

## Day 50: Capstone: routers · [lesson](lessons/day-50-capstone-routers.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/capstone/src/taskhook/deps.py`](../practice/capstone/src/taskhook/deps.py) + [`practice/capstone/src/taskhook/routers/tasks.py`](../practice/capstone/src/taskhook/routers/tasks.py) | Wiring + thin task routes |
| [ ] | 2 | [`practice/capstone/src/taskhook/main.py`](../practice/capstone/src/taskhook/main.py) | One error format, all handlers |
| [ ] | 3 | [`practice/capstone/src/taskhook/routers/auth.py`](../practice/capstone/src/taskhook/routers/auth.py) + [`practice/capstone/src/taskhook/routers/webhooks.py`](../practice/capstone/src/taskhook/routers/webhooks.py) | Remaining routers + docs polish |

Also [`practice/capstone/src/taskhook/routers/__init__.py`](../practice/capstone/src/taskhook/routers/__init__.py).

## Day 51: Capstone: auth and webhooks · [lesson](lessons/day-51-capstone-auth-webhooks.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/capstone/src/taskhook/security.py`](../practice/capstone/src/taskhook/security.py) | Real JWT auth |
| [ ] | 2 | [`practice/capstone/src/taskhook/webhooks/dispatcher.py`](../practice/capstone/src/taskhook/webhooks/dispatcher.py) | Signed webhook delivery in a worker |
| [ ] | 3 | [`practice/capstone/tests/unit/test_dispatcher.py`](../practice/capstone/tests/unit/test_dispatcher.py) | Retries, recovery and tests |

Also [`practice/capstone/src/taskhook/webhooks/__init__.py`](../practice/capstone/src/taskhook/webhooks/__init__.py).

## Day 52: Capstone: integration tests · [lesson](lessons/day-52-capstone-integration-tests.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/capstone/tests/conftest.py`](../practice/capstone/tests/conftest.py) + [`practice/capstone/tests/integration/test_auth.py`](../practice/capstone/tests/integration/test_auth.py) | Fixtures + auth tests |
| [ ] | 2 | [`practice/capstone/tests/integration/test_tasks.py`](../practice/capstone/tests/integration/test_tasks.py) | 12+ task tests |
| [ ] | 3 | [`practice/capstone/tests/integration/test_webhooks.py`](../practice/capstone/tests/integration/test_webhooks.py) | Webhooks end-to-end + coverage gate |

## Day 53: Descriptors, `__init_subclass__` · [lesson](lessons/day-53-descriptors.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day53/validated_range.py`](../practice/day53/validated_range.py) + [`practice/day53/test_validated_range.py`](../practice/day53/test_validated_range.py) | One validating descriptor, many fields |
| [ ] | 2 | [`practice/day53/typed_field.py`](../practice/day53/typed_field.py) | A small model system |
| [ ] | 3 | [`practice/day53/registry.py`](../practice/day53/registry.py) | A plugin registry with checks |

## Day 54: `ExitStack`, itertools · [lesson](lessons/day-54-exitstack-itertools.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day54/itertools_tour.py`](../practice/day54/itertools_tour.py) + [`practice/day54/test_itertools_tour.py`](../practice/day54/test_itertools_tour.py) | One small function per tool |
| [ ] | 2 | [`practice/day54/merge_logs.py`](../practice/day54/merge_logs.py) + [`practice/day54/logs/a.log`](../practice/day54/logs/a.log) + [`practice/day54/logs/b.log`](../practice/day54/logs/b.log) + [`practice/day54/logs/c.log`](../practice/day54/logs/c.log) | Merge sorted logs lazily, then group |
| [ ] | 3 | [`practice/day54/resources.py`](../practice/day54/resources.py) | All-or-nothing setup with `pop_all` |

Type the log lines yourself (sorted by time within each file).

## Day 55: Performance and memory · [lesson](lessons/day-55-performance.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day55/timeit_lab.py`](../practice/day55/timeit_lab.py) | Measure 6 pairs and explain |
| [ ] | 2 | [`practice/day55/slow_report.py`](../practice/day55/slow_report.py) + [`practice/day55/fast_report.py`](../practice/day55/fast_report.py) | A 10×+ speed-up through algorithms |
| [ ] | 3 | [`practice/day55/slots_memory.py`](../practice/day55/slots_memory.py) | Measure memory choices |

## Day 56: Algorithm katas · [lesson](lessons/day-56-algorithm-katas.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | Kata 1 | [`practice/day56/longest_unique.py`](../practice/day56/longest_unique.py) | Sliding window |
| [ ] | Kata 2 | [`practice/day56/merge_intervals.py`](../practice/day56/merge_intervals.py) | Sort + sweep |
| [ ] | Kata 3 | [`practice/day56/course_order.py`](../practice/day56/course_order.py) | Topological sort |
| [ ] | Tests | [`practice/day56/test_katas.py`](../practice/day56/test_katas.py) | Edge cases + brute-force comparison |

## Day 57: Structured LLM workflows · [lesson](lessons/day-57-llm-structured-output.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/day57/llm_hello.py`](../practice/day57/llm_hello.py) | One call, one stream, measured |
| [ ] | 2 | [`practice/day57/extractor.py`](../practice/day57/extractor.py) | Text in, validated object out |
| [ ] | 3 | [`practice/day57/extract_batch.py`](../practice/day57/extract_batch.py) + [`practice/day57/test_extractor.py`](../practice/day57/test_extractor.py) | Concurrent batch, tested for free |

Setup: `uv add anthropic` and credentials (see the lesson). `results.jsonl` is created by the program.

## Day 58: Capstone quality audit · [lesson](lessons/day-58-capstone-audit.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | [`practice/capstone/AUDIT.md`](../practice/capstone/AUDIT.md) | `mypy --strict` to zero |
| [ ] | 2 | `capstone/pyproject.toml` (Ruff settings) | Strict Ruff + branch coverage |
| [ ] | 3 | [`practice/capstone/scripts/check.ps1`](../practice/capstone/scripts/check.ps1) | Review checklist + one command + CI |

The CI file goes at the repository root: `.github/workflows/ci.yml` (not pre-created: an empty workflow file would fail on GitHub).

## Day 59: Packaging and README · [lesson](lessons/day-59-packaging-readme.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | 1 | `capstone/pyproject.toml` metadata | Metadata and a wheel |
| [ ] | 2 | [`practice/capstone/src/taskhook/cli.py`](../practice/capstone/src/taskhook/cli.py) | CLI entry points |
| [ ] | 3 | [`practice/capstone/CHANGELOG.md`](../practice/capstone/CHANGELOG.md) + [`practice/capstone/scripts/dev.ps1`](../practice/capstone/scripts/dev.ps1) | README, CHANGELOG, one-command setup |

`capstone/README.md` is created by `uv init` on Day 46. Deployment files from Day 45 style: [`practice/capstone/Dockerfile`](../practice/capstone/Dockerfile), [`practice/capstone/.dockerignore`](../practice/capstone/.dockerignore), [`practice/capstone/docker-compose.yml`](../practice/capstone/docker-compose.yml).

## Day 60: Graduation · [lesson](lessons/day-60-graduation.md)
| ✓ | Drill | File | Goal |
|---|---|---|---|
| [ ] | Build | `practice/day60/` (created with `uv init` in the lesson) | LinkShelf in 60 minutes, offline |
| [ ] | Retro | [`practice/day60/RETRO.md`](../practice/day60/RETRO.md) | Rubric scores, gaps, next path |

---

**Totals:** 42 drills and tasks to tick.
