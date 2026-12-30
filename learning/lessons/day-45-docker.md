# Day 45: Docker and uv

**Time:** 2–3 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1, Drill 1 (a standalone project + first image) |
| 2 | Level 2 and 3, Drill 2 (multi-stage, non-root) |
| 3 | Level 4, Drill 3 (compose with PostgreSQL) |

**Today you will:**
- Package the docs API into a container image that runs the same everywhere.
- Build small, safe images: multi-stage, cached dependencies, non-root user.
- Run the API and PostgreSQL together with Docker Compose.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Setup (once)
1. Install **Docker Desktop** for Windows (with the WSL 2 backend) and start it.
2. Check it:
```powershell
docker --version
docker run --rm hello-world
```
✅ `Hello from Docker!`

---

## Warm-up (5 min, from Days 01–44, answer before opening)
1. What does `uv.lock` record, and why commit it?
2. What does `uv sync` do?
3. Where should the database URL and secret key come from in the API (Day 26 and 40)?
4. Which command applies all Alembic migrations (Day 38)?
5. What does `--host 0.0.0.0` mean for a server, compared to `127.0.0.1`?

<details><summary>Answers</summary>

1. The exact version of every package (and its sub-dependencies). Committing it makes every install identical.
2. Makes `.venv` match the lock file exactly: installs what's missing, removes what's extra.
3. Environment variables (or `.env`), read by `Settings`.
4. `alembic upgrade head`.
5. `0.0.0.0` listens on all network interfaces (reachable from outside). `127.0.0.1` only from the same machine (inside a container: only from inside the container).
</details>

---

## Level 1: Beginner: images and containers

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Image** | A packaged, read-only file system: OS files + Python + your dependencies + your code. |
| **Container** | A running instance of an image. Isolated: its own files, processes and network. |
| **Dockerfile** | A recipe of steps to build an image. |
| **Layer** | Each step of the Dockerfile creates a layer. Unchanged layers are **cached** and reused. |
| **Registry** | A server storing images (Docker Hub, GitHub Container Registry). |
| **Compose** | A tool that starts several containers together, from a `docker-compose.yml` file. |
| **Volume** | Storage that lives outside the container, so data survives when the container is replaced. |

### Step 1: Make `docs_api` a standalone project
Until now `docs_api` used the root `learnpy` environment. An image should contain **only** what the API needs.
```powershell
cd practice/docs_api
uv init --bare --no-workspace --name docs-api
uv add "fastapi[standard]" "sqlalchemy[asyncio]" aiosqlite alembic pydantic-settings "pwdlib[argon2]" pyjwt httpx
uv add --dev pytest pytest-cov ruff mypy
```
✅ `practice/docs_api/pyproject.toml`, `uv.lock` and a `.venv` of its own. From now on, run everything for the API
from inside `practice/docs_api` (`uv run pytest`, `uv run fastapi dev app/main.py`). Run the tests once to check.

### Step 2: The Dockerfile building blocks
| Instruction | Does |
|---|---|
| `FROM python:3.13-slim` | start from an official image (slim = smaller Debian base) |
| `COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/` | copy the uv binaries from uv's own image |
| `WORKDIR /app` | the working folder for the next steps |
| `COPY pyproject.toml uv.lock ./` | copy files from your folder into the image |
| `RUN uv sync --locked --no-dev` | run a command at **build** time |
| `ENV KEY=value` | set an environment variable |
| `EXPOSE 8000` | document the port the app uses |
| `CMD ["fastapi", "run", "app/main.py", "--port", "8000"]` | the command run when the container **starts** |

### Step 3: Build and run
```powershell
docker build -t docs-api .
docker run --rm -p 8000:8000 docs-api
```
`-p 8000:8000` maps your machine's port 8000 to the container's. ✅ http://localhost:8000/docs works.

### Step 4: `.dockerignore`
Like `.gitignore`, for the build: `.venv`, `__pycache__`, `*.db`, `.env`, `.pytest_cache`, `.git`.
Without it, your local `.venv` (Windows binaries!) and secrets get copied into the image.

---

## Level 2: Intermediate: layer caching with uv

### Order matters
Docker reuses a layer only if it and every layer before it are unchanged. Your code changes often; your dependencies rarely. So:
```
1. copy pyproject.toml + uv.lock
2. install dependencies only          ← cached until the lock file changes
3. copy the code
4. install the project itself (fast)
```
uv supports exactly this:
```dockerfile
RUN uv sync --locked --no-dev --no-install-project
COPY . .
RUN uv sync --locked --no-dev
```
✅ Change one line of code and rebuild: the dependency step says `CACHED`, and the build takes seconds.

### Useful uv settings in images
| Setting | Why |
|---|---|
| `ENV UV_COMPILE_BYTECODE=1` | compile `.pyc` files at build time → faster start |
| `ENV UV_LINK_MODE=copy` | avoids warnings about hard links across file systems |
| `ENV PATH="/app/.venv/bin:$PATH"` | so `fastapi`, `alembic`, `python` come from the project environment |
| `--locked` | fail if `uv.lock` doesn't match `pyproject.toml` (never build from a stale lock) |

### Configuration at run time
Images must not contain secrets. Pass them when the container starts:
```powershell
docker run --rm -p 8000:8000 -e SECRET_KEY=... -e DATABASE_URL=... docs-api
```
or `--env-file .env`. Your `Settings` class reads them, nothing else changes.

---

## Level 3: Advanced: multi-stage and non-root

### Multi-stage builds
Stage 1 (**builder**) has uv and builds `.venv`. Stage 2 (**runtime**) copies **only** `.venv` and the code. uv and build caches stay behind.
```dockerfile
FROM python:3.13-slim AS builder
...
FROM python:3.13-slim
COPY --from=builder /app /app
```

### Don't run as root
If someone breaks into your app, root inside the container makes everything worse. Create a user and switch to it:
```dockerfile
RUN useradd --create-home --uid 1000 app
USER app
```
Files copied before `USER` belong to root and are read-only for `app`: that's fine for code. A SQLite file needs a writable folder (or use PostgreSQL).

### Health checks
```dockerfile
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"
```
Docker marks the container healthy or unhealthy. Compose and orchestrators use it.

### Inspect what you built
```powershell
docker images docs-api                 # size
docker history docs-api                # layers and their sizes
docker run --rm -it docs-api bash      # look around inside (overrides CMD)
```

---

## Level 4: Expert: Compose with PostgreSQL

### Async driver for PostgreSQL
```powershell
uv add asyncpg
```
The URL becomes `postgresql+asyncpg://user:password@db:5432/docs`. `db` is the **service name** in Compose: containers find each other by name.
Alembic stays sync: give it `postgresql+psycopg://...` (`uv add "psycopg[binary]"`), or use Alembic's async template. Your settings can hold both URLs.

### The compose file, in words
```
services:
  db:   image postgres:17, env POSTGRES_USER/PASSWORD/DB, a named volume for /var/lib/postgresql/data,
        a healthcheck with pg_isready
  api:  build: ., ports 8000:8000, env DATABASE_URL pointing to db, depends_on db (condition: service_healthy),
        command: run migrations, then start the server
volumes:
  pgdata:
```
```powershell
docker compose up --build        # start everything, see logs
docker compose down              # stop and remove containers (the volume stays)
docker compose down -v           # also delete the volume (all data!)
docker compose exec db psql -U docs     # a SQL shell inside the db container
```

### Professional notes
- **Pin versions** for reproducible builds: `python:3.13-slim`, `postgres:17`, a specific uv image tag (`ghcr.io/astral-sh/uv:0.x.y`) instead of `latest`.
- **One process per container.** The API and the database are separate services.
- **Migrations at start:** `alembic upgrade head && fastapi run ...` in the command works for one instance. With many instances, run migrations as a separate one-off job.
- **Workers:** `fastapi run --workers 4` starts several processes. Remember in-process queues (Day 43) are per process.
- **Logs go to stdout.** Docker collects them; don't write log files inside containers.
- **Image scanning** (`docker scout`, Trivy) finds known vulnerabilities in the base image.

---

## Pitfalls
- **No `.dockerignore`** → your Windows `.venv` lands in a Linux image and nothing works, or `.env` secrets end up in the image.
- **`COPY . .` before installing dependencies** → every code change reinstalls everything.
- **Server listening on `127.0.0.1` inside the container** → unreachable from your machine. `fastapi run` uses `0.0.0.0` by default; `fastapi dev` doesn't.
- **`localhost` in `DATABASE_URL`** inside a container → means the container itself. Use the service name `db`.
- **`depends_on` without a health condition** → the API starts before PostgreSQL accepts connections.
- **`docker compose down -v`** by accident → the database is gone.
- **Line endings:** shell scripts written on Windows with CRLF fail in Linux (`/bin/sh^M: not found`). Set the file to LF in VS Code.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Build / run | `docker build -t name .` · `docker run --rm -p 8000:8000 --env-file .env name` |
| uv in images | `COPY --from=ghcr.io/astral-sh/uv:<tag> /uv /uvx /bin/` · `uv sync --locked --no-dev --no-install-project` then `uv sync --locked --no-dev` |
| Env | `UV_COMPILE_BYTECODE=1` · `UV_LINK_MODE=copy` · `PATH="/app/.venv/bin:$PATH"` |
| Safety | multi-stage · `USER app` · no secrets in the image · `.dockerignore` |
| Compose | `docker compose up --build` · `down` · `down -v` (data loss) · `exec db psql` |
| Postgres | `postgresql+asyncpg://user:pw@db:5432/name` · healthcheck `pg_isready` · `condition: service_healthy` |

---

## REPL explorations (use the terminal)
1. `docker images`: how big is `python:3.13-slim` compared to `python:3.13`?
2. Change one line of `app/main.py` and rebuild. Which steps are `CACHED`?
3. `docker run --rm docs-api whoami` (after adding `USER`). What does it print?
4. `docker compose ps`: what does the `STATUS` column show for `db` once it's healthy?
5. Stop with `down`, start again with `up`. Is your data still there? And after `down -v`?

<details><summary>Answers</summary>

1. Slim is several times smaller (roughly 150 MB vs 1 GB+). Exact sizes change with versions.
2. Everything up to and including the dependency install. Only the code copy and the final sync run again.
3. `app`.
4. `Up ... (healthy)`.
5. Yes after `down` (the volume stays). No after `down -v`.
</details>

---

## Drills (write every line yourself, no copy-paste)

All files go in `practice/docs_api/`. All the content is yours.

### Drill 1: Beginner: a first working image
**Goal:** the API running in a container.
**Files:** `Dockerfile`, `.dockerignore`.

**Requirements:**
- Step 1 of Level 1 done (standalone project, tests pass inside `practice/docs_api`).
- A single-stage Dockerfile using `python:3.13-slim` and uv, with the dependency layer cached.
- `docker build` + `docker run -p 8000:8000` → `/docs` works and `/health` returns 200.
- Pass `SECRET_KEY` with `-e`. The image contains no `.env` and no `.venv` from your machine.

<details><summary>Hint 1</summary>Check what's in the image: `docker run --rm -it docs-api ls -la /app`.</details>
<details><summary>Hint 2</summary>If `fastapi: not found`, the `.venv/bin` folder isn't on `PATH` (or use `uv run fastapi ...` in `CMD`).</details>
<details><summary>Hint 3</summary>For SQLite in a container, make the DB path a setting and point it at a folder that exists and is writable.</details>

### Drill 2: Intermediate: multi-stage, non-root, health check
**Goal:** a production-shaped image.

**Requirements:**
- Two stages: builder (with uv) and runtime (without uv).
- `UV_COMPILE_BYTECODE=1`, `UV_LINK_MODE=copy`, a pinned uv image tag.
- A non-root `app` user, and a `HEALTHCHECK` on `/health`.
- Write the image size before and after in `practice/docs_api/DOCKER.md`, with `docker history` notes.

<details><summary>Hint 1</summary>The runtime stage must use the **same** Python base image, so the `.venv` paths and binaries match.</details>
<details><summary>Hint 2</summary>`docker inspect --format "{{.State.Health.Status}}" <container>` shows the health status.</details>
<details><summary>Hint 3</summary>`docker run --rm docs-api whoami` should print `app`.</details>

### Drill 3: Advanced: Compose with PostgreSQL
**Goal:** API + database with one command.
**File:** `docker-compose.yml`.

**Requirements:**
- `db` (postgres:17, named volume, healthcheck) and `api` (built from your Dockerfile).
- `uv add asyncpg` (and a sync driver for Alembic). Migrations run before the server starts.
- `docker compose up --build` → register, log in, create a workspace in `/docs`. `down` + `up` → the data is still there.
- Note in `DOCKER.md` anything that behaved differently on PostgreSQL than on SQLite.

<details><summary>Hint 1</summary>Env vars in compose: `environment:` with `DATABASE_URL: postgresql+asyncpg://docs:docs@db:5432/docs`.</details>
<details><summary>Hint 2</summary>`command: sh -c "alembic upgrade head && fastapi run app/main.py --port 8000"`.</details>
<details><summary>Hint 3</summary>If migrations fail on PostgreSQL but worked on SQLite, look at string lengths, booleans and `server_default` values: PostgreSQL is stricter.</details>

### Expert stretch goals (optional)
1. Run the test suite inside a container against the compose PostgreSQL (a `test` service or `docker compose run`).
2. Add a GitHub Actions workflow (YAML) that builds the image on every push.
3. Use `docker scout quickview docs-api` (or Trivy) and write what it found.

---

## Self-check (tick honestly before saying "done")
- [ ] I can explain image, container, layer, volume and compose in plain words.
- [ ] I can write a cached uv Dockerfile **without looking at this page**.
- [ ] I know why multi-stage and non-root matter.
- [ ] I can pass configuration at run time, never baking secrets in.
- [ ] I can run the API with PostgreSQL in compose and keep data across restarts.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 46: Capstone architecture and scaffold](day-46-capstone-scaffold.md)
