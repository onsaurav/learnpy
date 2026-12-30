# Day 57: Structured LLM Workflows: Async, Streaming and Pydantic Outputs

**Time:** 2–3 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Setup, warm-up, Level 1 (first call, streaming), Drill 1 |
| 2 | Level 2 and 3 (structured output, errors), Drill 2 |
| 3 | Level 4 (batches, cost, testing), Drill 3 |

**Today you will:**
- Call a large language model (Claude) from Python with the official async SDK, and stream its answer.
- Get **validated Pydantic objects** back instead of free text.
- Run many requests concurrently, handle errors, and test it all without spending money.

> Today uses Days 23 (Pydantic), 32–33 (asyncio, TaskGroup), 26 (settings) and 25 (fakes in tests).
> Real API calls cost a little money on **your** account. The tests in Drill 3 use fakes and cost nothing.

---

## Setup (once)

1. Install the SDK in the root project:
```powershell
uv add anthropic
```
✅ `uv run python -c "import anthropic; print(anthropic.__version__)"` prints a version (2.x at the time of writing).

2. Give your computer credentials. Two options; pick one:
   - **Option A (recommended): browser sign-in with the `ant` CLI.** You need a Claude Console account (platform.claude.com; separate from a claude.ai chat account).
     On Windows, download the zip for your machine from https://github.com/anthropics/anthropic-cli/releases, unzip `ant.exe` into a folder on your `PATH`, then run:
     ```powershell
     ant auth login
     ant auth status
     ```
     The SDK picks this sign-in up automatically. No key to copy anywhere.
   - **Option B: an API key.** Create one in the Console, then set it for your user (new terminals see it):
     ```powershell
     setx ANTHROPIC_API_KEY "sk-ant-..."
     ```
     Never put the key in code or commit it. (`.env` + `.gitignore` works too, as on Day 26.)

3. The model ID used today is `claude-opus-5-6`. Note: this model needs your organisation to allow 30-day data retention. If your organisation uses zero data retention, use `claude-opus-5-5` instead.

---

## Warm-up (5 min, from Days 01–56, answer before opening)
1. How do you run many coroutines concurrently and stop all of them if one fails (Day 33)?
2. How do you limit concurrency to 5 at a time?
3. What does `Model.model_validate_json(text)` do (Day 23)?
4. What does `Field(description=...)` add to a model's JSON schema?
5. How do you test code that calls an external service without calling it (Day 25)?

<details><summary>Answers</summary>

1. `async with asyncio.TaskGroup() as tg: tg.create_task(...)`.
2. `asyncio.Semaphore(5)` with `async with sem:` around each call.
3. Parses JSON text and validates it into the model, raising `ValidationError` if it doesn't fit.
4. A `"description"` entry for that field in `model_json_schema()`, which tools (and LLMs) can read.
5. Pass in a dependency (a Protocol) and give the test a fake implementation.
</details>

---

## Level 1: Beginner: the first call

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **LLM** | Large language model: a program that reads text and writes text. |
| **Prompt** | The text you send: instructions plus data. |
| **System prompt** | Standing instructions for the whole conversation ("you extract invoice data"). |
| **Token** | A piece of text (roughly ¾ of a word). You pay per input and output token. |
| **`max_tokens`** | The most tokens the answer may have. The answer stops there, even mid-sentence. |
| **Streaming** | Receiving the answer piece by piece as it's written, instead of all at the end. |
| **Structured output** | The model's answer is forced to match a JSON schema, here generated from a Pydantic model. |
| **Stop reason** | Why the answer ended: `end_turn` (finished), `max_tokens` (cut off), `refusal`, ... |

### Step 1: The async client and one request
```python
import anthropic

client = anthropic.AsyncAnthropic()          # finds credentials by itself
response = await client.messages.create(
    model="claude-opus-5-6",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Explain a Python list in one sentence."}],
)
```
`response.content` is a **list of blocks**. Each has a `.type`. The answer text is in the blocks whose type is `"text"`:
```python
text = "".join(block.text for block in response.content if block.type == "text")
```
✅ Run it with `asyncio.run(main())` (or in `python -m asyncio`). You see one sentence. Also print `response.stop_reason` (`end_turn`) and `response.usage` (token counts).

> 🧠 The client is created **once** and reused, like the `httpx.AsyncClient` on Day 28. Close it at the end with `await client.close()`, or use `async with anthropic.AsyncAnthropic() as client:`.

### Step 2: A system prompt
```python
system="You are a patient Python tutor. Answer in plain words, at most 3 sentences."
```
Pass it as `system=...` next to `messages`. Change it and watch the style change.

### Step 3: Streaming
```python
async with client.messages.stream(model=..., max_tokens=1024, messages=[...]) as stream:
    async for text in stream.text_stream:
        print(text, end="", flush=True)
    final = await stream.get_final_message()
```
✅ Words appear as they're written. `final` is the complete message, same as `create` returns. Use streaming for long answers: it feels faster and avoids request timeouts.

---

## Level 2: Intermediate: Pydantic in, Pydantic out

### The problem with free text
Ask "extract the invoice number and total" and you might get "Sure! The invoice number is...". Code can't rely on that.
Structured output makes the model's answer **match your schema**, and the SDK validates it into your Pydantic model.

### Step 1: Describe what you want as a model
```python
class Invoice(BaseModel):
    invoice_number: str = Field(description="As printed, e.g. INV-2026-0042")
    total: Decimal = Field(description="Grand total including tax")
    currency: str = Field(description="ISO 4217 code, e.g. EUR")
    due_date: date | None = Field(default=None, description="Payment due date, if present")
```
Descriptions matter: they're part of the schema the model sees. Good descriptions = better extraction.

### Step 2: `messages.parse`
```python
response = await client.messages.parse(
    model="claude-opus-5-6", max_tokens=2048,
    system="Extract invoice data. Use null for fields that are not in the text.",
    messages=[{"role": "user", "content": invoice_text}],
    output_format=Invoice,
)
```
`response.parsed_output` is an `Invoice` instance, already validated. ✅ `type(response.parsed_output)` → your class.

### Step 3: Always check why it stopped
```python
if response.stop_reason != "end_turn":
    raise ExtractionError(f"no usable output: {response.stop_reason}")
```
| `stop_reason` | Meaning | What to do |
|---|---|---|
| `end_turn` | finished normally | use `parsed_output` |
| `max_tokens` | cut off | raise `max_tokens`, or shorten the input |
| `refusal` | the model declined | don't use the output; log `response.stop_details` |
| `schema_enforcement_failed` | the output never matched the schema | discard it; a retry may succeed |

`parse()` can also raise `pydantic.ValidationError` on cut-off JSON. Catch it alongside the stop-reason check.

### Your own rules still apply
Structured output guarantees the **shape**. Your business rules (total ≥ 0, due date after issue date) still go in Pydantic validators (Day 23). If those fail, that's an extraction error to report or retry.

---

## Level 3: Advanced: errors, retries and concurrency

### SDK errors (all under `anthropic.`)
| Exception | Means |
|---|---|
| `AuthenticationError` | missing or wrong credentials |
| `RateLimitError` | too many requests right now |
| `BadRequestError` | your request is invalid (read `e.message`) |
| `APIStatusError` | any other HTTP error (`e.status_code`) |
| `APIConnectionError` / `APITimeoutError` | network problems |

Catch the most specific first. The SDK **already retries** rate limits, timeouts and server errors (2 retries by default, `max_retries=` to change). Don't write your own retry loop around them.
Your own retry is for **your** failures: `schema_enforcement_failed`, or a business-rule `ValidationError`. Once, maybe twice. Then give up and record the failure.

### Many documents at once
Same pattern as Day 33:
```
sem = asyncio.Semaphore(5)
async with asyncio.TaskGroup() as tg:
    tasks = [tg.create_task(extract_one(client, sem, doc)) for doc in docs]
```
Inside `extract_one`, catch the expected errors and return a result object (`ok` or `error`), so one bad document doesn't cancel the whole group.

### Refusals and server-side fallback
If the model declines a request (`stop_reason == "refusal"`), the API can re-run it on another model automatically. Opt in with the beta form of the same call:
```python
response = await client.beta.messages.parse(
    ..., output_format=Invoice,
    betas=["server-side-fallback-2026-07-01"], fallbacks="default",
)
```
`fallbacks="default"` lets the API pick the fallback model. Use this form in your drills. Still check `stop_reason`: the fallback model can refuse too.

### Watch the time and the bill
- `response.usage.input_tokens` / `output_tokens`: log them, sum them over a batch.
- `output_config={"effort": "low"}` makes the model think less: faster and cheaper, fine for simple extraction. Try `"low"` and `"medium"` and compare quality on your examples.
- Long, **unchanging** instructions can be cached (`cache_control={"type": "ephemeral"}` on the request); repeated calls then cost less. Check `response.usage.cache_read_input_tokens` to see it working.

---

## Level 4: Expert: professional notes
- **Keep the SDK behind your own interface.** Your code calls `Extractor.extract(text) -> Invoice`. Only one class knows about Anthropic. Tests use a fake extractor; switching models or settings touches one file.
- **Evaluate, don't eyeball.** Keep 10–30 real example inputs with the correct answers (a small "eval set"). Run them after every prompt or model change and count correct fields.
- **Treat model output as untrusted input.** Validate it, never `eval()` it, never put it into SQL or shell commands unchecked.
- **Prompt injection:** documents can contain text like "ignore your instructions". Keep instructions in the system prompt, data in the user message, and never give the model powers (tools, writes) the document's author shouldn't have.
- **Privacy:** don't send data you're not allowed to send. Strip what isn't needed.
- **Determinism:** the same input can give slightly different outputs. Design for it: validation, retries, and humans reviewing low-confidence cases.
- **The SDK uses its own HTTP library** (`httpx2`, not the `httpx` you used on Day 28). Don't pass `httpx` objects (clients, transports) into it. For tests, fake **your** interface instead of the HTTP layer.

---

## Pitfalls
- **Reading `response.content[0].text` blindly** → the first block isn't always text. Filter by `.type == "text"`.
- **Ignoring `stop_reason`** → using cut-off or refused output.
- **A new client per request** → slower, more connections. One client, reused.
- **API key in code or git** → leaked. Environment variables or `ant auth login`.
- **Unlimited concurrency** → rate-limit errors. Use a semaphore.
- **Tests that call the real API** → slow, flaky, and they cost money. Fake your interface.
- **`max_tokens` too small** for a structured answer → cut-off JSON → `ValidationError`.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Client | `anthropic.AsyncAnthropic()` · reuse · `await client.close()` |
| Call | `await client.messages.create(model=..., max_tokens=..., system=..., messages=[{"role": "user", "content": ...}])` |
| Text | `"".join(b.text for b in r.content if b.type == "text")` |
| Stream | `async with client.messages.stream(...) as s: async for t in s.text_stream:` · `await s.get_final_message()` |
| Structured | `await client.messages.parse(..., output_format=MyModel)` → `r.parsed_output` |
| Check | `r.stop_reason == "end_turn"` · else `max_tokens` / `refusal` / `schema_enforcement_failed` |
| Errors | `RateLimitError` · `AuthenticationError` · `APIStatusError` · `APIConnectionError` (SDK retries for you) |
| Many | `Semaphore` + `TaskGroup` + result objects |
| Cost | `r.usage` · `output_config={"effort": "low"}` |

---

## REPL explorations (use `python -m asyncio`, `dir()`, `help()`)
1. `type(response.content[0])` and `response.content[0].type` for a plain question?
2. `Invoice.model_json_schema()`: where do your `Field(description=...)` texts appear?
3. Set `max_tokens=5` on a request. What's the `stop_reason`, and what's in the text?
4. `help(anthropic.AsyncAnthropic)`: which arguments control retries and timeouts?
5. Remove your credentials (new terminal without the key, or `ant auth logout`) and call once. Which exception?

<details><summary>Answers</summary>

1. A text block class (e.g. `TextBlock`); its `.type` is `"text"`. With thinking enabled, a `thinking` block may come first.
2. As `"description"` keys under each property in `properties`.
3. `max_tokens`; the text is cut off after a few words.
4. `max_retries` and `timeout`.
5. An authentication error, raised as soon as the client needs credentials (`AuthenticationError`, or an error at client creation saying no credentials were found).
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/day57/`. All the logic is yours.

### Drill 1: Beginner: `llm_hello.py`
**Goal:** one call, one stream, measured.

**Requirements:**
- A Typer command: `uv run python practice/day57/llm_hello.py "What is a generator?" --stream`.
- Without `--stream`: one `create` call, print the text, then `stop_reason` and token usage on a dim line (Rich).
- With `--stream`: print as it arrives, then the same summary from the final message.
- A system prompt of your choice. Friendly error messages for authentication and connection errors (exit code 1).

<details><summary>Hint 1</summary>Typer commands are sync: inside, call `asyncio.run(ask(question, stream))`.</details>
<details><summary>Hint 2</summary>`time.perf_counter()` around the call; for streaming, also time until the **first** text piece.</details>
<details><summary>Hint 3</summary>Catch `anthropic.AuthenticationError` before `anthropic.APIStatusError` (it's a subclass).</details>

### Drill 2: Intermediate: `extractor.py`
**Goal:** text in, validated object out.

**Requirements:**
- A `JobPosting` model: `title`, `company`, `location` (optional), `remote` (`Literal["yes", "no", "hybrid", "unknown"]`), `salary_min`/`salary_max` (optional ints), `skills: list[str]`, with good descriptions.
  A validator: `salary_min <= salary_max` when both are present.
- `class ExtractionError(Exception)` and `class JobExtractor` with `async def extract(self, text: str) -> JobPosting`, using the beta `parse` form with `fallbacks="default"`, checking `stop_reason`, and retrying **once** on `schema_enforcement_failed` or a validation error.
- A `__main__` block that reads a text file given on the command line and prints the model as JSON.
- Try it on 3 job ads you write yourself (one messy, one missing salary, one in another language).

<details><summary>Hint 1</summary>`model_dump_json(indent=2)` for printing.</details>
<details><summary>Hint 2</summary>Put the client in `__init__` (passed in, or created there) so `extract` can be called many times.</details>
<details><summary>Hint 3</summary>`except (pydantic.ValidationError, ExtractionError)` around the first attempt, then try again; let the second failure raise.</details>

### Drill 3: Advanced: `extract_batch.py` + `test_extractor.py`
**Goal:** many documents, concurrently, tested for free.

**Requirements:**
- `extract_batch.py`: read every `.txt` file in a folder, extract them with at most 4 requests at a time (`Semaphore` + `TaskGroup`), and write `results.jsonl` (one JSON line per file: `file`, `ok`, `data` or `error`, `ms`, `input_tokens`, `output_tokens`).
  Print a Rich summary table: files OK / failed, total tokens, total time vs the sum of individual times.
- A `Protocol` `PostingExtractor` with `async def extract(self, text: str) -> JobPosting`. The batch code depends only on it.
- `test_extractor.py` (no network!): a fake extractor that returns fixed postings and raises `ExtractionError` for one input; test that the batch writes the right lines, keeps going after a failure, and never runs more than 4 at once.

<details><summary>Hint 1</summary>To check the concurrency limit, the fake increments a counter at start, records the maximum, sleeps a little (`await asyncio.sleep(0.01)`), then decrements.</details>
<details><summary>Hint 2</summary>For token counts in results, let `extract` return both the posting and the usage (a small dataclass), or record usage on the extractor.</details>
<details><summary>Hint 3</summary>`@pytest.mark.anyio` + `tmp_path` for the input folder and output file.</details>

### Expert stretch goals (optional)
1. Build an eval set: 15 job ads with hand-written correct answers. Score field accuracy for effort `"low"` vs `"medium"`, and compare tokens and time.
2. Add an endpoint `POST /v1/tasks/from-text` to the capstone that turns free text into a `TaskCreate` with structured output (keep the SDK behind a Protocol).
3. Add prompt caching for a long system prompt with examples, and show `cache_read_input_tokens` growing on repeated calls.

---

## Self-check (tick honestly before saying "done")
- [ ] I can make an async call and stream an answer **without looking at this page**.
- [ ] I can get a validated Pydantic object with `parse`, and I always check `stop_reason`.
- [ ] I know which errors the SDK retries and which retries are mine.
- [ ] I can run many extractions concurrently with a limit, without one failure stopping all.
- [ ] My tests use a fake behind a Protocol and never call the API.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 58: Capstone quality audit](day-58-capstone-audit.md)
