# Day 26: Structured Logging & Typed Configuration

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2 (logging) |
| 2 | Level 3 (settings), Drill 1, then Drill 2 if time allows |

**Today you will:**
- Replace debugging `print()` calls with proper logging: levels, timestamps, where it came from.
- Send logs to the console and to a file at the same time.
- Load settings (API keys, timeouts) from environment variables and a `.env` file, checked by Pydantic.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Setup (once)
```powershell
uv add pydantic-settings
```

---

## Warm-up (5 min, from Days 01–25, answer before opening)
1. What does `monkeypatch.setenv("KEY", "x")` do, and when is it undone?
2. What does `Field(gt=0)` check?
3. What does `__name__` contain inside a module that is imported as `app.db`?
4. How do you read an environment variable with a default, using only the standard library?
5. What's the difference between `except Exception as e:` with `raise` and without?

<details><summary>Answers</summary>

1. Sets an environment variable for one test. Undone after that test.
2. The value must be greater than 0.
3. `'app.db'`.
4. `os.environ.get("KEY", "default")`.
5. With a plain `raise`, the same error goes on up. Without it, the error is swallowed there.
</details>

---

## Level 1: Beginner: why not `print`?

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Logger** | An object you send messages to: `logger.info("started")`. |
| **Level** | How important a message is: DEBUG < INFO < WARNING < ERROR < CRITICAL. |
| **Handler** | Where messages go: the console, a file, a network service. |
| **Formatter** | How a message looks: time, level, logger name, text. |
| **Environment variable** | A named setting given to a program by the system, outside the code: `API_KEY=abc`. |
| **`.env` file** | A text file with `NAME=value` lines, loaded as settings in development. |

### `print` vs logging
| `print` | logging |
|---|---|
| Always on | Turned on/off by level, without changing code |
| No time, no source | Time, level, module, line number |
| Only the console | Console, files, services, all at once |
| You delete it before committing | It stays, as part of the program |

### Step 1: The quickest start
```python
import logging

logging.basicConfig(level=logging.INFO)
logging.info("server started")
logging.debug("you won't see this")
logging.warning("disk almost full")
```
✅ You should see:
```
INFO:root:server started
WARNING:root:disk almost full
```
The DEBUG message is hidden because the level is INFO: only INFO and above are shown.

### Step 2: One logger per module
```python
import logging

logger = logging.getLogger(__name__)

def load_orders() -> None:
    logger.info("loading orders")
```
> 🧠 Always write `logger = logging.getLogger(__name__)` at the top of each module.
> `__name__` is the module's name (`app.orders`), so every message says where it came from.

Loggers form a tree by their dotted names: `app.orders` is a child of `app`. Settings on `app` apply to all its children.

### Step 3: Formatting the message
```python
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
)
```
✅ `2026-12-30 10:15:02,123 INFO     app.orders: loading orders`

| Placeholder | Means |
|---|---|
| `%(asctime)s` | time |
| `%(levelname)s` | `INFO`, `ERROR`… (`-8s` pads to 8 characters) |
| `%(name)s` | logger name, usually the module |
| `%(message)s` | your text |
| `%(lineno)d` · `%(funcName)s` | line number · function name |

### Step 4: Pass values, don't build strings
```python
logger.info("loaded %d orders for %s", count, customer)
```
Not `logger.info(f"loaded {count} ...")`. With `%s` placeholders, the text is only built **if the message is shown**.
Linters (Ruff's `G` rules) flag f-strings in log calls.

---

## Level 2: Intermediate: errors, handlers, configuration

### Logging exceptions
```python
try:
    process(order)
except ValueError:
    logger.exception("could not process order %s", order.id)
```
`logger.exception` logs at ERROR level **and adds the full traceback**. Use it only inside an `except` block.

### Handlers: console and file at the same time
```python
console = logging.StreamHandler()
console.setLevel(logging.INFO)

file = logging.FileHandler("app.log", encoding="utf-8")
file.setLevel(logging.DEBUG)

formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
console.setFormatter(formatter)
file.setFormatter(formatter)

root = logging.getLogger()
root.setLevel(logging.DEBUG)
root.addHandler(console)
root.addHandler(file)
```
Now DEBUG and above go to the file, INFO and above to the console. A message passes **two** filters: the logger's level, then each handler's level.

### `dictConfig`: the same setup as data
```python
import logging.config

logging.config.dictConfig({
    "version": 1,
    "formatters": {"plain": {"format": "%(asctime)s %(levelname)s %(name)s: %(message)s"}},
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "plain", "level": "INFO"},
    },
    "root": {"handlers": ["console"], "level": "DEBUG"},
    "loggers": {"httpx": {"level": "WARNING"}},
})
```
`"loggers": {"httpx": ...}` quiets a noisy library. Real projects keep this in one function, `setup_logging()`,
called **once** at program start, never inside library modules.

### Rotating files
`logging.handlers.RotatingFileHandler("app.log", maxBytes=1_000_000, backupCount=3)` keeps at most 4 files of 1 MB.

---

## Level 3: Advanced: typed settings with `pydantic-settings`

### Step 1: A settings class
```python
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="APP_")

    api_key: SecretStr
    timeout_seconds: float = 5.0
    debug: bool = False
    allowed_hosts: list[str] = ["localhost"]
```

### Step 2: Provide values
A `.env` file next to where you run the program:
```
APP_API_KEY=abc123
APP_TIMEOUT_SECONDS=2.5
APP_DEBUG=true
APP_ALLOWED_HOSTS=["example.com", "localhost"]
```
| Type this | You should see |
|---|---|
| `s = Settings()` | values loaded from `.env` |
| `s.timeout_seconds` | `2.5` (converted from text) |
| `s.api_key` | `SecretStr('**********')` (hidden in logs and reprs!) |
| `s.api_key.get_secret_value()` | `'abc123'` |

Priority, highest first: **arguments** `Settings(debug=True)` → **real environment variables** → **`.env` file** → **defaults**.
A missing `api_key` everywhere → a clear `ValidationError` at startup, not a crash an hour later.

### Step 3: Load once, reuse
```python
from functools import cache

@cache
def get_settings() -> Settings:
    return Settings()
```
Every part of the program calls `get_settings()` and gets the same object (Day 14's `@cache`). FastAPI uses exactly this (Day 36).

### Step 4: Keep secrets out of git
Add `.env` to `.gitignore`. Commit a `.env.example` with fake values, so others know which settings exist.

---

## Level 4: Expert: professional notes
- **Libraries never configure logging.** They only create `getLogger(__name__)` and log. The application configures handlers, once.
- **Structured (JSON) logs** make logs searchable in tools like Loki, Elasticsearch or CloudWatch. Write a `Formatter` subclass that
  outputs `json.dumps({...})`, or use `structlog`.
- **`extra={"order_id": 7}`** adds fields to a record. A JSON formatter can include them.
- **Correlation IDs**: put a request ID into every log line of one request (Day 40 middleware), using `contextvars`.
- **Log levels in production:** INFO by default, DEBUG only while investigating. Never log secrets, passwords or full personal data.
- **`logging.getLogger().handlers`** shows what's installed. Duplicate lines usually mean a handler was added twice.
- **Twelve-factor config:** configuration comes from the environment, so the same code runs in dev, test and production.
- **Nested settings:** `env_nested_delimiter="__"` lets `APP_DB__URL` fill `settings.db.url`.

---

## Pitfalls
- **`basicConfig` does nothing the second time** (if handlers already exist). Call it once, at startup. `force=True` replaces them.
- **Logging in a module at import time** before logging is configured → messages vanish or use defaults.
- **`logger.error(e)`** inside `except` loses the traceback. Use `logger.exception("context")`.
- **Committing `.env`** with real keys. Rotate the keys if that happens.
- **`bool` settings:** `APP_DEBUG=0`, `false`, `no` all mean `False`. An empty value is an error.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Per module | `logger = logging.getLogger(__name__)` |
| Levels | DEBUG < INFO < WARNING < ERROR < CRITICAL |
| Log | `logger.info("x=%s", x)` · `logger.exception("msg")` in `except` |
| Quick setup | `logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")` |
| Real setup | `logging.config.dictConfig({...})` once at startup |
| Settings | `class Settings(BaseSettings): model_config = SettingsConfigDict(env_file=".env", env_prefix="APP_")` |
| Secrets | `SecretStr` · `.get_secret_value()` · `.env` in `.gitignore` |
| Reuse | `@cache def get_settings() -> Settings:` |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. What is `logging.getLogger().level` by default? What's its name (`logging.getLevelName(...)`)?
2. What do `logging.getLogger("a.b").parent` and `.name` show?
3. What does `logging.WARNING` equal as a number?
4. What happens with `Settings()` when `APP_TIMEOUT_SECONDS=fast`?
5. What does `print(Settings().model_dump())` show for the secret?

<details><summary>Answers</summary>

1. `30`, `'WARNING'`. That's why `logger.info` shows nothing until you configure logging.
2. The `a` logger if it exists, otherwise the root logger. Name `'a.b'`.
3. `30`. DEBUG 10, INFO 20, ERROR 40, CRITICAL 50.
4. `ValidationError`: "Input should be a valid number".
5. `SecretStr('**********')`.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/day26/`. All the logic is yours.

### Drill 1: Beginner: `practice/day26/log_setup.py`
**Goal:** replace prints with logging.

1. A `setup_logging(level: str)` function using `basicConfig` with time, level, logger name and message.
2. A small `process(numbers)` function that logs: INFO when starting, DEBUG for each number, WARNING for negative numbers,
   and `logger.exception` when a number is zero (it divides by it).
3. Run it twice: with level `"INFO"` and with `"DEBUG"`. Note the difference in a comment at the bottom.

<details><summary>Hint 1</summary>`logging.basicConfig(level=level)` accepts the level as text like `"INFO"`.</details>
<details><summary>Hint 2</summary>Use `%s` placeholders, not f-strings, in the log calls.</details>
<details><summary>Hint 3</summary>Catch `ZeroDivisionError` around the division, log it, and continue with the next number.</details>

### Drill 2: Intermediate: `practice/day26/settings.py` + `practice/day26/.env` + `practice/day26/.env.example`
**Goal:** typed settings with a secret.

1. `Settings` with prefix `SHOP_`: `api_key` (secret, required), `base_url` (default `https://api.example.com`),
   `timeout` (0.5–30 seconds), `retries` (0–5), `debug` (bool), `admin_emails` (list).
2. `get_settings()` cached.
3. Print the settings **without** leaking the key, then print only the last 4 characters of the key.
4. Show: missing key → a friendly one-line error. A real environment variable beats the `.env` value
   (`$env:SHOP_DEBUG="false"` in PowerShell, then run).
5. Add `practice/day26/.env` to `.gitignore`.

<details><summary>Hint 1</summary>`env_file` is relative to the working directory. Build it from `Path(__file__).parent` to run from anywhere.</details>
<details><summary>Hint 2</summary>`Field(ge=0.5, le=30)` works in settings like in any Pydantic model.</details>
<details><summary>Hint 3</summary>In PowerShell, `Remove-Item Env:SHOP_DEBUG` removes the variable again.</details>

### Drill 3: Advanced: `practice/day26/app_logging.py`
**Goal:** production-style logging setup.

1. `setup_logging(settings)` with `dictConfig`: console (INFO, or DEBUG when `settings.debug`) and a rotating file
   `practice/day26/logs/app.log` (DEBUG, 100 KB, 3 backups). Create the folder if needed.
2. A `JsonFormatter` for the file: one JSON object per line with `time`, `level`, `logger`, `message`, and any `extra` fields.
3. Quiet a noisy logger name (`"noisy.lib"`) to WARNING.
4. A test file `practice/day26/test_app_logging.py` that uses `caplog` to check a warning is logged with the right extra field.

<details><summary>Hint 1</summary>`class JsonFormatter(logging.Formatter): def format(self, record): ...`</details>
<details><summary>Hint 2</summary>Extra fields become attributes on the `record`. Compare `vars(record)` with a fresh `LogRecord` to find them.</details>
<details><summary>Hint 3</summary>`caplog.records[0].order_id` reads an extra field.</details>

### Expert stretch goals (optional)
1. Add a correlation ID with `contextvars.ContextVar` and a `logging.Filter` that adds it to every record.
2. Nested settings: `SHOP_DB__URL` and `SHOP_DB__POOL_SIZE` filling `settings.db`.
3. Log the time each `process` call takes with your Day 13 timer, at DEBUG level.

---

## Self-check (tick honestly before saying "done")
- [ ] I can set up logging and create a module logger **without looking at this page**.
- [ ] I know the 5 levels in order and why `logger.info` shows nothing by default.
- [ ] I use `logger.exception` inside `except` blocks.
- [ ] I can write a `BaseSettings` class that reads `.env` and environment variables.
- [ ] I keep secrets in `SecretStr` and `.env` out of git.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 27: CLIs with Typer and Rich](day-27-typer-rich.md)
