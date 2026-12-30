# Day 37: SQLAlchemy 2.0 ORM & Typed Models

**Time:** 3 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up and Level 1 (models, create, add, get) |
| 2 | Level 2 (queries, relationships) and Drill 1 |
| 3 | Level 3 (repository + FastAPI), then Drill 2 if time allows |

**Today you will:**
- Describe database tables as typed Python classes.
- Create, read, update and delete rows without writing SQL by hand.
- Wrap the database in a repository, and plug it into your API with `Depends`.

> If anything fails, stop and tell your AI tutor: **"I'm stuck at step X"** plus the error text.

---

## Setup (once)
```powershell
uv add sqlalchemy
```

---

## Warm-up (5 min, from Days 01–36, answer before opening)
1. Why use `?` placeholders in `sqlite3` instead of f-strings (Day 31)?
2. What does `with con:` do for a `sqlite3` connection?
3. What does a `yield` dependency let you do per request?
4. What's `Mapped` likely to mean, given what you know about type hints?
5. What's a repository, compared to the `DocumentStore` you wrote on Day 35?

<details><summary>Answers</summary>

1. Safety against SQL injection and broken quoting.
2. Runs a transaction: commit at the end, rollback on errors.
3. Set something up (a connection), give it to the endpoint, then clean up.
4. "This attribute is mapped to a database column of this type."
5. The same idea: a class that hides storage details behind simple methods, but backed by a real database.
</details>

---

## Level 1: Beginner: tables as classes

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **ORM** | Object-Relational Mapper: rows become Python objects, columns become attributes. |
| **Engine** | The object that knows how to connect to a database (`sqlite:///docs.db`). |
| **Session** | A "unit of work": you add and change objects, then `commit()` saves them all in one transaction. |
| **Model** | A class mapped to a table. |
| **Primary key** | The unique id column of a table. |
| **Foreign key** | A column pointing to another table's primary key: `document.workspace_id → workspaces.id`. |

### Step 1: Define models
`practice/docs_api/app/models.py`:
```python
from datetime import datetime
from sqlalchemy import ForeignKey, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class Workspace(Base):
    __tablename__ = "workspaces"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    documents: Mapped[list["Document"]] = relationship(back_populates="workspace", cascade="all, delete-orphan")

class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    body: Mapped[str] = mapped_column(default="")
    owner: Mapped[str] = mapped_column(String(50), index=True)
    workspace_id: Mapped[int] = mapped_column(ForeignKey("workspaces.id"))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    workspace: Mapped[Workspace] = relationship(back_populates="documents")
```
| Piece | Meaning |
|---|---|
| `class Base(DeclarativeBase)` | the parent of all your models; it collects their table definitions in `Base.metadata` |
| `__tablename__` | the table's name in the database |
| `Mapped[int]` | the Python type. `Mapped[str \| None]` makes the column nullable |
| `mapped_column(...)` | column options: `primary_key`, `unique`, `index`, `default`, `ForeignKey` |
| `relationship(...)` | a Python-level link to related objects, not a column |

### Step 2: Create the tables and a session (in a script or the REPL)
```python
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

engine = create_engine("sqlite:///docs.db", echo=True)   # echo=True prints the SQL it runs
Base.metadata.create_all(engine)                          # CREATE TABLE ... for every model
```
✅ With `echo=True` you see the `CREATE TABLE workspaces (...)` statements. A file `docs.db` appears.

### Step 3: Add and commit
```python
with Session(engine) as session:
    team = Workspace(name="Team")
    team.documents.append(Document(title="Plan", owner="ada"))
    session.add(team)
    session.commit()
```
- `session.add(obj)` marks it for saving. Related objects (the document) are saved too.
- `commit()` writes everything in **one transaction**. Until then nothing is saved.
- After the commit, `team.id` and the document's `id` are filled in by the database.

### Step 4: Read back
```python
with Session(engine) as session:
    doc = session.get(Document, 1)       # by primary key, or None
    print(doc.title, doc.workspace.name)  # follows the relationship
```

---

## Level 2: Intermediate: queries

### `select()` statements
```python
from sqlalchemy import select

stmt = select(Document).where(Document.owner == "ada").order_by(Document.created_at.desc()).limit(10)
docs = session.scalars(stmt).all()      # list[Document]
```
| Part | Meaning |
|---|---|
| `select(Document)` | "give me Document objects" |
| `.where(Document.owner == "ada")` | a filter. `==` on a column builds SQL, it doesn't compare now |
| `.order_by(...desc())` | sorting |
| `.limit(10).offset(20)` | pagination |
| `session.scalars(stmt)` | runs it; `.all()` a list, `.first()` one or None, `.one()` exactly one |

### More filters
| Python | SQL |
|---|---|
| `Document.title.ilike("%plan%")` | case-insensitive contains |
| `Document.owner.in_(["ada", "bob"])` | `IN (...)` |
| `Document.body != ""` | not empty |
| `and_(a, b)` / `or_(a, b)` | combine; several arguments to `.where(a, b)` also mean AND |
| `Document.workspace_id.is_(None)` | `IS NULL` |

### Counting and grouping
```python
from sqlalchemy import func

session.scalar(select(func.count()).select_from(Document))                  # one number
session.execute(select(Document.owner, func.count()).group_by(Document.owner)).all()   # [('ada', 3), ...]
```
`session.execute(...)` returns rows (tuples). `session.scalars(...)` returns the first column of each row: your objects.

### Update and delete
```python
doc = session.get(Document, 1)
doc.title = "New title"     # just change the attribute
session.delete(other_doc)
session.commit()            # both changes saved together
```
The session tracks changes to loaded objects. That's the "unit of work".

### Relationships
- `workspace.documents` is a list. Appending adds a document to that workspace.
- `cascade="all, delete-orphan"`: deleting a workspace deletes its documents.
- `back_populates` keeps both sides in sync: `doc.workspace` and `workspace.documents`.

---

## Level 3: Advanced: repository + FastAPI

### A repository class
```python
class DocumentRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, doc_id: int) -> Document:
        doc = self.session.get(Document, doc_id)
        if doc is None:
            raise DocumentNotFound(doc_id)
        return doc

    def list(self, *, owner: str | None = None, q: str | None = None, limit: int = 20, offset: int = 0) -> list[Document]:
        stmt = select(Document).order_by(Document.id)
        if owner:
            stmt = stmt.where(Document.owner == owner)
        if q:
            stmt = stmt.where(Document.title.ilike(f"%{q}%"))
        return list(self.session.scalars(stmt.limit(limit).offset(offset)))
```
Statements are built **step by step**: each `.where` returns a new statement. `f"%{q}%"` here is safe: it's a **value**
that SQLAlchemy sends as a parameter, not SQL text.

### One session per request
`app/db.py`:
```python
engine = create_engine("sqlite:///docs.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(engine, expire_on_commit=False)

def get_session() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session
```
`app/deps.py`:
```python
SessionDep = Annotated[Session, Depends(get_session)]

def get_documents(session: SessionDep) -> DocumentRepository:
    return DocumentRepository(session)
```
- `check_same_thread=False` is needed for SQLite because FastAPI runs `def` endpoints in a thread pool.
- `expire_on_commit=False` keeps loaded attributes readable after `commit()`, so you can return the object in the response.

### ORM objects in responses
Pydantic can read attributes from ORM objects:
```python
class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
```
Then `return doc` (a `Document` ORM object) from an endpoint typed `-> DocumentOut` just works.

### Creating tables at startup (for now)
Day 38 replaces this with migrations. Until then, call `Base.metadata.create_all(engine)` in the app's lifespan:
```python
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    Base.metadata.create_all(engine)
    yield

app = FastAPI(lifespan=lifespan)
```

---

## Level 4: Expert: professional notes
- **SQLAlchemy has two layers:** Core (tables, `select`, SQL expressions) and ORM (classes, sessions). 2.0 style uses `select()` for both.
- **Old 1.x style** (`session.query(Document).filter(...)`) still exists in tutorials. Use `select()` in new code.
- **The N+1 problem:** looping over 100 documents and reading `doc.workspace` can run 100 extra queries. Day 39 fixes it with `selectinload`.
- **Transactions:** keep them short. One request = one session = usually one commit.
- **Constraints belong in the database too** (`unique`, `nullable`, foreign keys), not only in Pydantic. The DB is the last line of defence.
  A `unique` violation raises `sqlalchemy.exc.IntegrityError`: catch it in the repository and raise your own `DuplicateTitle`.
- **`echo=True`** while learning. Seeing the SQL is the fastest way to understand the ORM.
- **Testing:** an in-memory SQLite engine (`"sqlite://"`) with `StaticPool` gives each test a fresh, fast database.

---

## Pitfalls
- **Forgetting `commit()`** → nothing saved, no error.
- **Using `and`/`or`/`in` in `.where`** → Python evaluates them immediately. Use `and_`, `or_`, `.in_()`.
- **`DetachedInstanceError`** when reading a relationship after the session closed. Load what you need before closing, or use eager loading (Day 39).
- **Mutable defaults:** `default=[]` in `mapped_column` is shared. Use `default=list` or a server default.
- **Changing models without migrating** → `create_all` never changes existing tables. Day 38 fixes that.

---

## Cheat sheet (review this tomorrow morning)
| Group | Know by heart |
|---|---|
| Base | `class Base(DeclarativeBase): pass` |
| Model | `__tablename__` · `id: Mapped[int] = mapped_column(primary_key=True)` · `Mapped[str \| None]` = nullable |
| Link | `ForeignKey("table.id")` · `relationship(back_populates=...)` |
| Engine | `create_engine("sqlite:///x.db", echo=True)` · `Base.metadata.create_all(engine)` |
| Session | `with Session(engine) as s:` · `s.add(obj)` · `s.commit()` · `s.get(Model, id)` · `s.delete(obj)` |
| Query | `s.scalars(select(M).where(M.x == 1).order_by(...).limit(n)).all()` |
| Count | `s.scalar(select(func.count()).select_from(M))` |
| FastAPI | `sessionmaker(engine, expire_on_commit=False)` · `yield` session dependency · `from_attributes=True` |

---

## REPL explorations (use `echo=True`, `dir`, `help`)
1. What does `print(select(Document).where(Document.owner == "ada"))` show?
2. What does `Document.owner == "ada"` evaluate to, by itself?
3. What does `session.get(Document, 999)` return?
4. What's in `Base.metadata.tables`?
5. With `echo=True`, how many SQL statements does `session.commit()` run after changing two documents?

<details><summary>Answers</summary>

1. The SQL text: `SELECT documents.id, ... FROM documents WHERE documents.owner = :owner_1`.
2. A SQL expression object (`BinaryExpression`), not `True`/`False`.
3. `None`.
4. A dict of table name → `Table` objects.
5. Two `UPDATE` statements inside one transaction, then `COMMIT`.
</details>

---

## Drills (write every line yourself, no copy-paste)

Everything goes in `practice/docs_api/`. All the logic is yours.

### Drill 1: Beginner: `app/models.py` + `scripts/try_models.py`
**Goal:** models you can create and query from a script.

1. `Workspace` and `Document` as in Level 1, plus `tags: Mapped[str] = mapped_column(default="")` (comma-separated for now).
2. `scripts/try_models.py`: create an in-memory engine with `echo=True`, create tables, add 2 workspaces with 3 documents each,
   then print: all documents of one workspace, documents whose title contains "plan", the number of documents per owner.
3. Delete one workspace and show its documents are gone (cascade).

<details><summary>Hint 1</summary>`create_engine("sqlite://")` is an in-memory database.</details>
<details><summary>Hint 2</summary>Run it from `practice/docs_api` with `uv run python -m scripts.try_models` so `import app.models` works.</details>
<details><summary>Hint 3</summary>A `scripts/__init__.py` (empty) makes `scripts` a package.</details>

### Drill 2: Intermediate: `app/db.py` + `app/repository.py`
**Goal:** a repository with CRUD and filters.

`WorkspaceRepository` (`create`, `get`, `list`, `delete`) and `DocumentRepository` (`create(workspace_id, data, owner)`,
`get`, `list(workspace_id=None, owner=None, q=None, limit, offset)`, `update(doc_id, changes: dict)`, `delete`).
- Missing rows → `WorkspaceNotFound` / `DocumentNotFound`.
- A duplicate workspace name → catch `IntegrityError`, roll back, raise `DuplicateName`.
- Test it with a small pytest file using an in-memory engine (`practice/docs_api/tests/test_repository.py`).

<details><summary>Hint 1</summary>A test fixture: engine `"sqlite://"` with `poolclass=StaticPool` and `connect_args={"check_same_thread": False}`, `create_all`, yield a session.</details>
<details><summary>Hint 2</summary>`update` can loop `for key, value in changes.items(): setattr(doc, key, value)`.</details>
<details><summary>Hint 3</summary>`session.rollback()` before raising `DuplicateName`, or the session stays in a failed state.</details>

### Drill 3: Advanced: the API on the database
**Goal:** replace the in-memory store from Days 35–36.

1. `get_session` dependency, repository dependencies, `create_all` in the lifespan.
2. New routes: `POST/GET /workspaces`, `GET /workspaces/{id}/documents`. Documents now belong to a workspace.
3. All existing document routes use `DocumentRepository`. Response models with `from_attributes=True`.
4. Your Day 36 tests must pass again, with `get_session` overridden to use an in-memory database.
5. Restart the server: data is still there.

<details><summary>Hint 1</summary>The exception handlers from Day 35 keep working: the repository raises the same domain errors.</details>
<details><summary>Hint 2</summary>The override returns a generator function that yields a session from the test engine.</details>
<details><summary>Hint 3</summary>Add `docs.db` to `.gitignore`.</details>

### Expert stretch goals (optional)
1. Replace the comma-separated tags with a real `Tag` table and a many-to-many relationship (an association table).
2. Add a `DocumentRepository.search(q)` that ranks title matches before body matches.
3. Count the SQL queries of `GET /workspaces/{id}/documents` with `echo=True`. Remember the number for Day 39.

---

## Self-check (tick honestly before saying "done")
- [ ] I can define typed models with keys and a relationship **without looking at this page**.
- [ ] I can add, get, query, update and delete with a session.
- [ ] I know `scalars` vs `execute` and `get` vs `select`.
- [ ] I can provide one session per request with a `yield` dependency.
- [ ] I can return ORM objects through Pydantic response models.
- [ ] Drill 1 done. (Drills 2–3 are a bonus.)

**Next:** [Day 38: Migrations with Alembic](day-38-alembic.md)
