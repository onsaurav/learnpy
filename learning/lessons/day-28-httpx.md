# Day 28: Consuming REST APIs Cleanly with httpx

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2 |
| 2 | Level 3, Drill 1, then Drill 2 if time allows |

**Today you will:**
- Call a real web API, send parameters and read JSON answers.
- Handle the things that go wrong: timeouts, error status codes, bad data.
- Wrap an API in a small typed client, and test it without the internet.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Setup (once)
```powershell
uv add httpx
```

---

## Warm-up (5 min, from Days 01–27, answer before opening)
1. Which Pydantic method turns a dict into a model?
2. What does a `with` block guarantee (Day 13)?
3. What does `Mock().method.side_effect = ConnectionError()` do?
4. Where should a function get its helpers so it's easy to test (Day 21)?
5. What does `@retry(3, (ConnectionError,))` from Day 14 do?

<details><summary>Answers</summary>

1. `Model.model_validate(data)`.
2. The cleanup runs, even if the block raises an error.
3. Calling the method raises that error.
4. From outside (dependency injection), e.g. as constructor parameters.
5. Calls the function up to 3 times while it raises `ConnectionError`.
</details>

---

## Level 1: Beginner: your first request

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **HTTP** | The protocol web clients and servers talk. A **request** goes out, a **response** comes back. |
| **Method** | What you want: `GET` (read), `POST` (create), `PUT`/`PATCH` (change), `DELETE`. |
| **URL** | The address: `https://api.open-meteo.com/v1/forecast?latitude=52.5`. |
| **Query parameters** | The `?key=value&...` part of a URL. |
| **Status code** | A number in the response: 2xx ok, 4xx your mistake, 5xx the server's problem. |
| **Headers** | Extra information on a request or response: `Authorization`, `Content-Type`. |
| **JSON body** | Data sent or received as JSON text. |

### Step 1: A GET request in the REPL
We'll use **Open-Meteo**, a free weather API that needs no key.
```python
import httpx

response = httpx.get(
    "https://api.open-meteo.com/v1/forecast",
    params={"latitude": 52.52, "longitude": 13.41, "current": "temperature_2m"},
    timeout=10.0,
)
```
| Type this | You should see |
|---|---|
| `response.status_code` | `200` |
| `response.url` | the full URL with `?latitude=52.52&...` added |
| `response.headers["content-type"]` | `'application/json; charset=utf-8'` |
| `data = response.json()` | a dict |
| `data["current"]["temperature_2m"]` | a number, the temperature in Berlin |

- `params={...}` builds the query string for you, with correct escaping. Never glue URLs together by hand.
- `timeout=10.0` stops waiting after 10 seconds. httpx's default is 5 seconds.

### Step 2: Status codes
| Range | Means | Example |
|---|---|---|
| 200–299 | success | 200 OK, 201 Created, 204 No Content |
| 400–499 | the **request** is wrong | 400 Bad Request, 401 Unauthorized, 404 Not Found, 422 invalid data, 429 too many requests |
| 500–599 | the **server** failed | 500 Internal Server Error, 503 Unavailable |

### Step 3: Turn bad status codes into errors
```python
response = httpx.get("https://api.open-meteo.com/v1/forecast", params={"latitude": 999}, timeout=10)
response.raise_for_status()
```
✅ `httpx.HTTPStatusError: Client error '400 Bad Request' for url '...'`

> 🧠 A 404 or 500 is **not** an exception by itself. httpx gives you the response. Call `raise_for_status()`
> right after every request, unless you handle the status yourself.

---

## Level 2: Intermediate: a proper client

### Step 1: Use a `Client` in a `with` block
```python
with httpx.Client(base_url="https://api.open-meteo.com/v1", timeout=10.0) as client:
    response = client.get("/forecast", params={"latitude": 52.52, "longitude": 13.41, "current": "temperature_2m"})
    response.raise_for_status()
```
Why a `Client`:
- It **reuses connections** (connection pooling): much faster for several requests to the same server.
- `base_url`, `timeout` and `headers` are set once.
- `with` closes the connections at the end (Day 13).

### Step 2: Sending data and headers
```python
client = httpx.Client(base_url="https://httpbin.org", headers={"User-Agent": "learnpy/0.1"})
r = client.post("/post", json={"name": "Ada"})
r.json()["json"]           # {'name': 'Ada'}: httpbin echoes what you sent
```
| Argument | Sends |
|---|---|
| `params={...}` | query parameters in the URL |
| `json={...}` | a JSON body (and sets `Content-Type: application/json`) |
| `data={...}` | a form body |
| `headers={...}` | extra headers, e.g. `{"Authorization": "Bearer <token>"}` |

### Step 3: The errors you should expect
```python
try:
    response = client.get("/forecast", params=params)
    response.raise_for_status()
except httpx.TimeoutException:
    ...   # the server was too slow
except httpx.HTTPStatusError as error:
    ...   # error.response.status_code tells you which
except httpx.RequestError as error:
    ...   # no connection at all: DNS, refused, network down
```
| Exception | When |
|---|---|
| `httpx.TimeoutException` | took longer than the timeout (a subclass of `RequestError`) |
| `httpx.ConnectError` | couldn't connect (a subclass of `RequestError`) |
| `httpx.RequestError` | any problem **sending** the request |
| `httpx.HTTPStatusError` | `raise_for_status()` found a 4xx or 5xx |
| `httpx.HTTPError` | the parent of both families |

### Step 4: Parse the response into a model
```python
from pydantic import BaseModel

class Current(BaseModel):
    time: datetime
    temperature_2m: float

class Forecast(BaseModel):
    latitude: float
    longitude: float
    current: Current

forecast = Forecast.model_validate_json(response.content)
```
Now the rest of your program gets a checked, typed object instead of a loose dict (Day 23).
If the API changes its format, you find out **here**, with a clear error.

---

## Level 3: Advanced: a typed wrapper you can test

### The shape of a good API client
```python
class WeatherClient:
    def __init__(self, http: httpx.Client) -> None:
        self._http = http                       # injected (Day 21)

    def current_temperature(self, lat: float, lon: float) -> float:
        response = self._http.get("/forecast", params={"latitude": lat, "longitude": lon, "current": "temperature_2m"})
        response.raise_for_status()
        return Forecast.model_validate_json(response.content).current.temperature_2m
```
The rest of your code calls `current_temperature(...)` and never sees URLs, params or JSON.

### Testing without the internet: `httpx.MockTransport`
```python
def handler(request: httpx.Request) -> httpx.Response:
    assert request.url.params["latitude"] == "52.52"
    return httpx.Response(200, json={"latitude": 52.52, "longitude": 13.41,
                                     "current": {"time": "2026-12-30T10:00", "temperature_2m": 3.5}})

def test_current_temperature() -> None:
    http = httpx.Client(transport=httpx.MockTransport(handler), base_url="https://test")
    assert WeatherClient(http).current_temperature(52.52, 13.41) == 3.5
```
- The **transport** is the part of httpx that actually sends bytes. `MockTransport` calls your function instead.
- Your handler can check the request **and** return any response: errors, slow responses, broken JSON.
- Built into httpx, no extra library needed.

### Retrying only what's worth retrying
Retry timeouts, connection errors, 429 and 5xx. **Never** retry 400, 401, 404 or 422: they will fail again.
Wait a little longer between attempts each time (exponential backoff: 0.5 s, 1 s, 2 s…). Your Day 14 `@retry` decorator
can do this with a list of exception types.

---

## Level 4: Expert: professional notes
- **Always set timeouts.** A request without one can hang your program forever. httpx defaults to 5 s, which is a good habit to keep explicit.
- **`httpx.Timeout(10.0, connect=3.0)`** sets different limits for connecting and reading.
- **One `Client` per program**, not per request. Creating clients repeatedly throws away the connection pool.
- **`event_hooks`** run on every request/response, e.g. to log calls or always `raise_for_status`.
- **Respect rate limits:** 429 responses often have a `Retry-After` header. Read it, and wait that long.
- **Secrets in headers**, never in URLs: URLs end up in logs. Load tokens from settings (Day 26).
- **`AsyncClient`** has the same API with `await` (Day 32). The `MockTransport` works for it too.
- **Streaming large downloads:** `with client.stream("GET", url) as r: for chunk in r.iter_bytes(): ...` avoids loading everything into memory (Day 12).
- **`respx`** is a popular library for more detailed HTTP mocking, if `MockTransport` ever feels too low-level.

---

## Pitfalls
- **Forgetting `raise_for_status()`** → you parse an error page as if it were data, and get a confusing error later.
- **`response.json()` on a non-JSON response** → `json.JSONDecodeError`. Check the status first.
- **Building URLs with f-strings** → broken with spaces or `&` in values. Use `params=`.
- **Creating a new client inside a loop** → slow, and may run out of connections.
- **Catching `Exception` around a request** hides bugs in your own code. Catch `httpx.HTTPError` (or the specific ones).

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Quick call | `httpx.get(url, params={...}, timeout=10.0)` |
| Client | `with httpx.Client(base_url=..., timeout=10.0, headers={...}) as client:` |
| Send | `params=` (URL) · `json=` (JSON body) · `headers=` |
| Response | `.status_code` `.json()` `.content` `.headers` `.raise_for_status()` |
| Errors | `TimeoutException` `ConnectError` ⊂ `RequestError` · `HTTPStatusError` · all ⊂ `HTTPError` |
| Parse | `Model.model_validate_json(response.content)` |
| Test | `httpx.Client(transport=httpx.MockTransport(handler), base_url="https://test")` |
| Retry | timeouts, connection errors, 429, 5xx · never other 4xx |

---

## REPL explorations (use only `dir`, `help`, and trying things)
1. What does `httpx.get("https://httpbin.org/status/503").status_code` give? Does it raise?
2. What is `response.elapsed` for a request?
3. What does `httpx.get("https://httpbin.org/delay/3", timeout=1)` raise?
4. What does `httpx.URL("https://a.com/x", params={"q": "a b&c"})` look like?
5. What's `httpx.HTTPStatusError.__mro__`?

<details><summary>Answers</summary>

1. `503`. No: only `raise_for_status()` raises.
2. A `timedelta`: how long it took.
3. `httpx.ReadTimeout` (a `TimeoutException`).
4. `https://a.com/x?q=a+b%26c`: escaped correctly.
5. `HTTPStatusError → HTTPError → Exception → ...`
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/day28/`. All the logic is yours.

### Drill 1: Beginner: `practice/day28/fetch_weather.py`
**Goal:** print the current weather for three cities.

1. Use one `httpx.Client` with `base_url="https://api.open-meteo.com/v1"` and a 10 s timeout.
2. For Berlin (52.52, 13.41), London (51.51, -0.13) and Tokyo (35.68, 139.69), request `current=temperature_2m,wind_speed_10m`.
3. Print a line per city: `Berlin      3.5 °C   wind 12.1 km/h`.
4. Call `raise_for_status()` and catch `httpx.HTTPError` with a friendly message.

<details><summary>Hint 1</summary>A list of tuples `(name, lat, lon)` and a `for` loop with unpacking.</details>
<details><summary>Hint 2</summary>Print `response.json()` once to see the exact shape before writing the parsing code.</details>
<details><summary>Hint 3</summary>Pad the name with `:<10` and the numbers with `:>5.1f` (Day 02).</details>

### Drill 2: Intermediate: `practice/day28/weather_client.py`
**Goal:** a typed client with proper error handling.

1. Pydantic models for the response (only the fields you use).
2. `WeatherClient(http: httpx.Client)` with `current(lat, lon) -> CurrentWeather` and
   `daily_max(lat, lon, days: int) -> list[tuple[date, float]]` (use `daily=temperature_2m_max&forecast_days=N`).
3. Your own exceptions: `WeatherError`, and `WeatherUnavailable(WeatherError)` for timeouts/5xx. Raise them `from` the httpx error.
4. A small `main()` that prints the next 5 days for one city.

<details><summary>Hint 1</summary>The `daily` part of the JSON has parallel lists `time` and `temperature_2m_max`. `zip(..., strict=True)` (Day 05).</details>
<details><summary>Hint 2</summary>Catch `httpx.TimeoutException` and check `error.response.status_code >= 500` for `HTTPStatusError`.</details>
<details><summary>Hint 3</summary>`mypy --strict` should pass. `response.json()` is `Any`, so go through the models instead.</details>

### Drill 3: Advanced: `practice/day28/test_weather_client.py`
**Goal:** test the client completely offline.

Using `httpx.MockTransport`:
1. A normal response is parsed correctly, and the request had the right query parameters.
2. A 500 response raises `WeatherUnavailable`. A 400 raises `WeatherError` but **not** `WeatherUnavailable`.
3. A handler that raises `httpx.ReadTimeout("slow", request=request)` → `WeatherUnavailable`.
4. Broken JSON / missing fields → `WeatherError` with a clear message.
5. Add retries for `WeatherUnavailable` (up to 3 attempts) and test that a handler failing twice then succeeding works,
   counting the calls.

<details><summary>Hint 1</summary>A fixture that builds a client from a handler function keeps the tests short (Day 25).</details>
<details><summary>Hint 2</summary>Catch `pydantic.ValidationError` in the client and raise `WeatherError` from it.</details>
<details><summary>Hint 3</summary>The handler can count calls with a list or a closure with `nonlocal` (Day 14).</details>

### Expert stretch goals (optional)
1. Add exponential backoff with a configurable `sleep` function, so tests don't actually wait.
2. Add an `event_hooks` logger that logs method, URL, status and time of every request (Day 26).
3. Write a tiny client for the GitHub API (`https://api.github.com/repos/{owner}/{repo}`) with a token from settings.

---

## Self-check (tick honestly before saying "done")
- [ ] I can make GET and POST requests with params, JSON and headers **without looking at this page**.
- [ ] I always set a timeout and call `raise_for_status()`.
- [ ] I know which httpx errors to catch and which status codes to retry.
- [ ] I can parse responses into Pydantic models.
- [ ] I can test an API client offline with `MockTransport`.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 29: Linting and idioms with Ruff](day-29-ruff.md)
