# Day 59: Packaging, README and One-Command Setup

**Time:** 2 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2 (packaging, CLI entry points), Drill 1 |
| 2 | Level 3 and 4 (README, one-command setup), Drills 2 and 3 |

**Today you will:**
- Build the capstone into a wheel, the standard Python package file.
- Add command-line entry points (`taskhook serve`, `taskhook migrate`).
- Write a README so that a stranger can run your project in 5 minutes.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Warm-up (5 min, from Days 01–58, answer before opening)
1. What does `[project.scripts]` in `pyproject.toml` do?
2. What's the difference between `dependencies` and dev dependencies?
3. What does `uv sync --locked` do differently from `uv sync`?
4. Which command starts the API in production mode (Day 35)?
5. What does `importlib.metadata.version("taskhook")` read?

<details><summary>Answers</summary>

1. Creates commands: `name = "package.module:function"` installs an executable that calls that function.
2. `dependencies` are needed to run the package; dev dependencies (`[dependency-groups] dev`) only to develop it (tests, linters) and aren't installed for users.
3. Fails if `uv.lock` is out of date with `pyproject.toml`, instead of updating it.
4. `fastapi run` (no reload, listens on `0.0.0.0`).
5. The installed package's version (from `pyproject.toml` at build time).
</details>

---

## Level 1: Beginner: what a package is

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Distribution** | A file you can install: a **wheel** (`.whl`, ready to install) or an **sdist** (`.tar.gz`, source). |
| **Build backend** | The tool that turns your project into those files (`uv_build`, hatchling, setuptools). |
| **Entry point / script** | A command created on install that runs one of your functions. |
| **Semantic versioning** | `MAJOR.MINOR.PATCH`: breaking change / new feature / bug fix. |
| **README** | The first file people read: what it is, how to run it, how to use it. |

### Step 1: Look at your metadata
Open `pyproject.toml`. Fill in `description`, `readme = "README.md"`, `requires-python = ">=3.13"`, `license`, `authors`,
and `[project.urls]` if you have a repository. Version: set `version = "1.0.0"` when today is done.

### Step 2: Build it
```powershell
cd practice/capstone
uv build
```
✅ `dist/taskhook-0.1.0.tar.gz` and `dist/taskhook-0.1.0-py3-none-any.whl`. A wheel is a zip file: open a copy with any zip tool and look inside. Your `src/taskhook/` package is there, but `tests/` isn't.

### Step 3: Install it somewhere else
```powershell
uv venv $env:TEMP\th-test
uv pip install --python $env:TEMP\th-test dist\taskhook-0.1.0-py3-none-any.whl
& "$env:TEMP\th-test\Scripts\python.exe" -c "import taskhook; print(taskhook.__file__)"
```
✅ The path points inside `th-test`, not your project folder. The package works on its own.

---

## Level 2: Intermediate: entry points

### A real CLI for the service
`uv init --package` created `taskhook = "taskhook:main"`. Replace it with a Typer app (Day 27):
```toml
[project.scripts]
taskhook = "taskhook.cli:app"
```
Commands to build:
| Command | Does |
|---|---|
| `taskhook serve --host 0.0.0.0 --port 8000 --workers 1` | runs the API with uvicorn (`uvicorn.run("taskhook.main:app", ...)`) |
| `taskhook migrate` | runs `alembic upgrade head` through Alembic's `command` API |
| `taskhook create-user EMAIL` | asks for a password with `typer.prompt(..., hide_input=True)` and creates a user |
| `taskhook version` | prints the installed version |

✅ After `uv sync`, `uv run taskhook --help` lists them.

### Package data: Alembic files
`taskhook migrate` must find `alembic.ini` and `migrations/` when installed as a wheel. Options:
- Move `migrations/` **inside** `src/taskhook/` and build the Alembic `Config` in code (`script_location` from `importlib.resources.files("taskhook") / "migrations"`). Robust for installed packages.
- Or keep them outside and only support running from the project folder (say so in the README).

Pick one and write the ADR.

---

## Level 3: Advanced: the README

A good README answers, in this order:
1. **What is it?** One paragraph. Who is it for?
2. **Quick start**: the fewest commands from `git clone` to a working `/docs` page. Test them on a clean folder.
3. **Configuration**: every setting, its default, and whether it's required (a table). Point to `.env.example`.
4. **Usage**: register, get a token, create a task, register a webhook: as `curl` (or `httpie`) examples with real output.
5. **Architecture**: a short summary and a link to `ARCHITECTURE.md`.
6. **Development**: how to run tests and checks (`scripts/check.ps1`), how to create a migration.
7. **Deployment**: `docker compose up --build`.
8. **Webhooks**: the payload format, headers, and how receivers verify the signature (a small snippet in Python).
9. **License.**

### Writing tips
- Commands in code blocks, one per line, copy-pasteable.
- Show expected output after commands, briefly.
- Short sentences; no marketing words.
- Keep it true: when the code changes, the README changes in the same commit.

---

## Level 4: Expert: one-command setup and release
- **One command for a new developer:** `uv sync` (environment) + `uv run taskhook migrate` + `uv run taskhook serve`. Or a `scripts/dev.ps1` that does all three and copies `.env.example` to `.env` if missing.
- **One command for production-like:** `docker compose up --build`.
- **Version in one place:** `pyproject.toml`. `uv version --bump minor` changes it. The app reads it with `importlib.metadata`.
- **A CHANGELOG.md:** "Added / Changed / Fixed" per version. Your future self will thank you.
- **Publishing:** `uv publish` uploads to PyPI (or a private index). For an app (not a library) people usually ship the Docker image instead; packaging still matters for the CLI and clean installs.
- **Tags:** `git tag v1.0.0` marks the release in history.

---

## Pitfalls
- **README commands nobody ran** → the first user fails at step 2. Test on a clean clone.
- **Files missing from the wheel** (templates, migrations) → works in the repo, fails when installed.
- **`tests/` inside the package** → shipped to users. Keep it outside `src/`.
- **Secrets in `.env.example`** → it's committed. Use placeholders.
- **Version written in two places** → they drift. One source.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Build | `uv build` → `dist/*.whl` + `*.tar.gz` |
| Scripts | `[project.scripts] name = "pkg.module:object"` |
| Version | `uv version --bump patch|minor|major` · `importlib.metadata.version("pkg")` |
| Data files | inside `src/pkg/` + `importlib.resources.files("pkg")` |
| README order | what · quick start · config · usage · architecture · dev · deploy · license |
| Release | CHANGELOG · `git tag vX.Y.Z` · `uv publish` or Docker image |

---

## REPL explorations (use the terminal)
1. List the files in your wheel (it's a zip): `uv run python -m zipfile -l dist\taskhook-*.whl`. Is `migrations/` there?
2. What's in the `.dist-info/entry_points.txt` file inside the wheel?
3. `uv version` and `uv version --bump minor --dry-run`: what do they print?
4. `importlib.resources.files("taskhook")`: what type is it?
5. Follow your own README's quick start in a fresh clone. Which step broke?

<details><summary>Answers</summary>

1. Only if it lives inside `src/taskhook/`.
2. A `[console_scripts]` section with `taskhook = taskhook.cli:app`.
3. The current version, and what it would become, without changing anything.
4. A `Traversable` (a path-like object, a `pathlib.Path` for normal installs).
5. Your answer; fix the README (or the code) until none break.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/capstone/`.

### Drill 1: Beginner: metadata and a wheel
- Complete metadata, `uv build`, install the wheel in a temporary environment and import it (Level 1 step 3).

<details><summary>Hint 1</summary>`uv run python -m zipfile -l` lists the wheel's contents.</details>
<details><summary>Hint 2</summary>If `README.md` isn't found during build, check `readme = "README.md"` and that the file exists next to `pyproject.toml`.</details>
<details><summary>Hint 3</summary>Delete `dist/` before rebuilding, so old files don't confuse you.</details>

### Drill 2: Intermediate: `src/taskhook/cli.py`
- The four commands of Level 2, with help texts, wired as `[project.scripts]`.
- `taskhook migrate` works from **any** folder (migrations inside the package).
- Tests for `version` and `create-user` with Typer's `CliRunner` (Day 27) and a temporary database.

<details><summary>Hint 1</summary>`Config()` without a file, then `cfg.set_main_option("script_location", str(files("taskhook") / "migrations"))` and the URL.</details>
<details><summary>Hint 2</summary>`create-user` is sync (Typer); call an async helper with `asyncio.run(...)`.</details>
<details><summary>Hint 3</summary>`CliRunner().invoke(app, ["create-user", "a@b.com"], input="secret123\nsecret123\n")` answers the prompts.</details>

### Drill 3: Advanced: README, CHANGELOG, one command
- `README.md` with all 9 sections, every command tested on a **fresh clone** (`git clone` into a temp folder).
- `CHANGELOG.md` with a `1.0.0` entry; version bumped to `1.0.0`; a `v1.0.0` git tag.
- `scripts/dev.ps1`: sync, copy `.env.example` if `.env` is missing, migrate, serve.

<details><summary>Hint 1</summary>For `curl` on Windows PowerShell 5.1, call `curl.exe` (plain `curl` is an alias for `Invoke-WebRequest`).</details>
<details><summary>Hint 2</summary>Ask someone else (or your tutor) to follow the README without help. Note where they hesitate.</details>
<details><summary>Hint 3</summary>`if (-not (Test-Path .env)) { Copy-Item .env.example .env }`.</details>

### Expert stretch goals (optional)
1. Publish the wheel to TestPyPI (`uv publish --publish-url https://test.pypi.org/legacy/`) and install it from there.
2. Generate API reference docs from `/openapi.json` into a static HTML page (e.g. with Redoc's CLI) and link it from the README.
3. A GitHub Actions release workflow: on a `v*` tag, build the wheel and the Docker image.

---

## Self-check (tick honestly before saying "done")
- [ ] I can build a wheel and explain what's in it **without looking at this page**.
- [ ] My CLI commands are installed via `[project.scripts]` and work from any folder.
- [ ] A stranger can follow my README from clone to a working API.
- [ ] Version, CHANGELOG and tag agree.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 60: Graduation: the 60-minute offline build](day-60-graduation.md)
