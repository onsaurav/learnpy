# Day 49: Capstone: Domain Services and Unit Tests

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2, Drill 1 |
| 2 | Level 3 and 4, Drills 2 and 3 |

**Today you will:**
- Put the business rules in one place: the service layer.
- Raise clear domain errors instead of HTTP errors.
- Unit-test every rule with fakes, in milliseconds, with no database and no HTTP.

> Build day: try every step from memory first.

---

## Warm-up (5 min, from Days 01–48, answer before opening)
1. What's the difference between a fake and a mock (Day 25)?
2. How do you define a custom exception with extra data?
3. What does `pytest.raises(X, match="...")` check?
4. What's a state machine, in one sentence?
5. Which layer turns `TaskNotFound` into a 404?

<details><summary>Answers</summary>

1. A fake is a small working implementation (an in-memory repo). A mock records calls and returns what you tell it.
2. A subclass of `Exception` with an `__init__` that stores the data and calls `super().__init__(message)`.
3. That `X` was raised and its message matches the regex.
4. A set of states with a list of allowed moves between them.
5. An exception handler in `main.py` (Day 50).
</details>

---

## Level 1: Beginner: domain errors

### One hierarchy for the whole app (`errors.py`)
```
TaskHookError                       ← base: catch-all for handlers
├── NotFound                        ← 404 family
│   ├── TaskNotFound
│   └── WebhookNotFound
├── Conflict                        ← 409 family
│   ├── EmailAlreadyRegistered
│   └── InvalidTransition
└── AuthError                       ← 401
    └── InvalidCredentials
```
Each carries what a handler needs to build a message: `TaskNotFound(task_id=7)`.
```python
class TaskNotFound(NotFound):
    def __init__(self, task_id: int) -> None:
        self.task_id = task_id
        super().__init__(f"task {task_id} not found")
```
A `code` class attribute (`code = "task_not_found"`) gives a stable string for API clients.

### Step 1: A service class
```python
class TaskService:
    def __init__(self, tasks: TaskRepo, events: EventPublisher) -> None:
        self.tasks = tasks
        self.events = events
```
It receives its collaborators (**dependency injection**), so tests pass fakes and the app passes real ones (Day 50 `deps.py`).

---

## Level 2: Intermediate: the rules

### Task status transitions
| From \ To | todo | doing | done |
|---|---|---|---|
| **todo** | — | ✅ | ✅ |
| **doing** | ✅ | — | ✅ |
| **done** | ❌ | ❌ | ❌ (`InvalidTransition`) |

Store it as data, not as a pile of `if`s:
```python
ALLOWED: dict[TaskStatus, set[TaskStatus]] = {TaskStatus.TODO: {TaskStatus.DOING, TaskStatus.DONE}, ...}
```
Then one check: `if new not in ALLOWED[current]: raise InvalidTransition(current, new)`.

### Methods to write
| Method | Rules |
|---|---|
| `create(owner_id, data)` | defaults, then publish `task.created` |
| `get(owner_id, task_id)` | not found or not yours → `TaskNotFound` |
| `list(owner_id, filters)` | returns a `TaskPage` |
| `update(owner_id, task_id, changes)` | status changes go through the transition check; publish `task.updated` |
| `complete(owner_id, task_id)` | transition to done; publish `task.completed` |
| `delete(owner_id, task_id)` | publish `task.deleted` with the task's data before it's gone |

### Events, decoupled
The service doesn't know about webhooks. It calls `await self.events.publish(owner_id, "task.completed", payload)`.
`EventPublisher` is a `Protocol`. On Day 51 the real one creates `Delivery` rows and queues them; in tests, a fake records the calls.

---

## Level 3: Advanced: unit tests with fakes

### What a unit test looks like here
```python
@pytest.mark.anyio
async def test_complete_twice_is_rejected(service: TaskService) -> None:
    task = await service.create(owner_id=1, data=TaskCreate(title="Write tests"))
    await service.complete(owner_id=1, task_id=task.id)
    with pytest.raises(InvalidTransition):
        await service.complete(owner_id=1, task_id=task.id)
```
The `service` fixture builds `TaskService(InMemoryTaskRepo(), RecordingPublisher())`. No database, no app. ✅ Each test runs in a few milliseconds.

### Test the matrix with `parametrize`
Every cell of the transition table is a case: `(from, to, allowed)`. 9 cases, one test function.

### Check events
`RecordingPublisher.events` is a list of `(owner_id, event, payload)`. Assert the right event was published, once, with the right data, and **not** published when the operation failed.

### Time in services
`created_at`/`updated_at` come from the database. If a rule needs "now" (e.g. overdue), pass a `clock: Callable[[], datetime]` into the service. Tests pass a fixed clock.

---

## Level 4: Expert: notes
- **Services are where the value is.** Most bugs that matter are rule bugs. Unit tests here give the most confidence per line.
- **Keep services free of frameworks**: no FastAPI, no SQLAlchemy queries, only repos and Protocols. Then they're portable (a CLI, a worker, another API).
- **Don't over-abstract.** If a "service" only forwards to a repository, that's fine for now; rules will come.
- **Events after commit:** in production, publish only after the transaction commits, or use the outbox pattern (Day 43), so you never notify about something that was rolled back.
- **Mutation testing** (e.g. `mutmut`) changes your code on purpose and checks the tests fail. It finds weak tests.

---

## Pitfalls
- **`HTTPException` in a service** → breaks the layering; the service can't be used outside FastAPI.
- **Rules spread across routers and repos** → nobody knows where "done can't be redone" lives.
- **Publishing events before the change is valid** → webhooks for things that never happened.
- **Fakes that behave differently from the real repo** (e.g. no owner filter) → green tests, broken app. Day 52 integration tests catch this.
- **Huge fixtures** → write small builder helpers instead.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Errors | one base class · families (`NotFound`, `Conflict`, `AuthError`) · data on the instance · a `code` string |
| Service | collaborators via `__init__` · Protocol types · no HTTP, no SQL |
| Rules as data | `ALLOWED: dict[State, set[State]]` |
| Events | `EventPublisher` Protocol · fake records calls |
| Tests | fixture builds service with fakes · `parametrize` the matrix · assert events |

---

## REPL explorations
1. `issubclass(TaskNotFound, NotFound)` and `issubclass(TaskNotFound, TaskHookError)`?
2. `str(TaskNotFound(7))`?
3. `except NotFound as e:` catches `WebhookNotFound`?
4. What does `TaskStatus.DONE in ALLOWED[TaskStatus.TODO]` return with your table?
5. How long does your whole unit test folder take: `uv run pytest tests/unit -q`?

<details><summary>Answers</summary>

1. Both `True`.
2. `'task 7 not found'` (whatever you passed to `super().__init__`).
3. Yes, it's a subclass.
4. `True`.
5. Well under a second, if no database is involved.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/capstone/`.

### Drill 1: Beginner: `errors.py`
- The hierarchy above (plus any errors your design needs), each with a `code` and useful attributes.
- 4+ tests: messages, subclass relations, attributes.

<details><summary>Hint 1</summary>`code: ClassVar[str] = "task_not_found"`.</details>
<details><summary>Hint 2</summary>`InvalidTransition(current, new)` can build the message `cannot move task from done to todo`.</details>
<details><summary>Hint 3</summary>Keep `errors.py` free of any imports from your own code except enums.</details>

### Drill 2: Intermediate: `services.py`
- `UserService` (register with duplicate check, authenticate), `TaskService` (all methods above), `WebhookService` (create with a generated secret, list, delete, list deliveries).
- The transition table as data. Events published through the Protocol.
- The service commits through a unit-of-work or a session passed in. Follow the rule you wrote on Day 48.

<details><summary>Hint 1</summary>`secrets.token_urlsafe(32)` for webhook secrets.</details>
<details><summary>Hint 2</summary>`authenticate` raises the **same** `InvalidCredentials` for "no such email" and "wrong password".</details>
<details><summary>Hint 3</summary>For commits: a tiny `Committer` Protocol with `async def commit()`; the fake does nothing (or counts calls).</details>

### Drill 3: Advanced: `tests/unit/test_services.py`
- 20+ fast unit tests: the full transition matrix (parametrized), owner isolation, events published (and not published on failure), register/authenticate cases.
- `uv run pytest tests/unit --cov=taskhook.services --cov-report=term-missing`: aim for 95%+ on `services.py`.

<details><summary>Hint 1</summary>A `RecordingPublisher` with `self.events: list[tuple[int, str, dict[str, object]]]`.</details>
<details><summary>Hint 2</summary>For the password, pass a hasher Protocol to `UserService`, with a fast fake in unit tests.</details>
<details><summary>Hint 3</summary>The "Missing" lines are usually `raise` branches. One test each.</details>

### Expert stretch goals (optional)
1. Add an "overdue" rule using an injected clock, and `GET /tasks?overdue=true` later.
2. Try `uv run --with mutmut mutmut run` on `services.py` and fix the weak tests it finds.
3. Write the transition table as a Mermaid state diagram in `ARCHITECTURE.md`.

---

## Self-check (tick honestly before saying "done")
- [ ] Every business rule lives in `services.py`, and I can point to it.
- [ ] Services raise domain errors and import nothing from FastAPI.
- [ ] I can write a service + fake-based unit test **without looking at this page**.
- [ ] The transition matrix is fully tested.
- [ ] `pytest`, `ruff`, `mypy` are green.
- [ ] Drill 1 done. (Drills 2–3 are a bonus, but Drill 2 is needed for Day 50.)

**Next:** [Day 50: Capstone: routers and exception handlers](day-50-capstone-routers.md)
