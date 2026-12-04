# AI-Powered Citizen Benefit and Opportunity Navigator

A full-stack web application that helps Indian citizens discover government schemes (scholarships, healthcare, employment, housing, pensions, agriculture, MSME support, etc.), check **transparent, rule-based eligibility**, and get **AI-assisted, source-grounded explanations**.

> **Important:** Results are informational only and are **not** an official government eligibility decision. Always confirm on the official scheme portal before applying.

## Project status

| Phase | Scope | Status |
|---|---|---|
| 1 | Architecture, repo structure, DB design, environment setup | **Done (design + scaffold)** |
| 2 | FastAPI, PostgreSQL, models, Alembic, seed scripts | Next |
| 3–10 | Auth, schemes, eligibility, AI, frontend, admin, testing, docs | Planned |

Nothing in this repository has been run against a real database or browser yet. Each phase will state exactly what was executed and what you must verify.

## Documentation

- [Architecture, flows, AI workflow, risks, 12-week plan](docs/architecture.md)
- [Database design and ER diagram](docs/database.md)

## Phase 1 setup (Windows, PowerShell)

Phase 1 only needs the database running and the Python environment prepared. Run each block in the terminal named in its heading.

### 0. Prerequisites (one time)

Install Git, Python 3.11/3.12, Node.js 20/22 LTS, Docker Desktop (WSL2), VS Code. Verify in **any PowerShell window**:

```powershell
git --version
python --version
node --version
npm --version
docker --version
docker compose version
```

### 1. Terminal A – repo root: create your env file

```powershell
cd path\to\citizen-benefit-navigator
Copy-Item .env.example .env
# Generate a secret and paste it as JWT_SECRET_KEY in .env
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

Edit `.env` in VS Code and set `JWT_SECRET_KEY` and the passwords. Never commit `.env`.

### 2. Terminal A – repo root: start PostgreSQL + pgvector

```powershell
docker compose up -d
docker compose ps
```

Expected: service `db` is `running` and `healthy` after a few seconds.

Verify the pgvector extension is available:

```powershell
docker exec -it cbn-postgres psql -U cbn_user -d cbn_db -c "CREATE EXTENSION IF NOT EXISTS vector; SELECT extname FROM pg_extension;"
```

Expected output includes a row `vector`.

### 3. Terminal B – `backend/`: Python virtual environment

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If activation is blocked: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then retry.
The first install is large because `sentence-transformers` pulls in PyTorch. This is expected.

### Troubleshooting

| Symptom | Likely fix |
|---|---|
| `docker: error during connect` | Start Docker Desktop and wait until it says "running" |
| Port 5432 already in use | Stop local Postgres, or change `POSTGRES_PORT` mapping in `docker-compose.yml` and `DATABASE_URL` |
| `Activate.ps1 cannot be loaded` | Run the `Set-ExecutionPolicy` command above |
| Very slow/failed `pip install` | Retry on a stable connection; tell me and I will provide a lighter `EMBEDDING_PROVIDER=none` requirements file |

## Phase 1 checkpoint

Files created: `docker-compose.yml`, `.env.example`, `.gitignore`, `backend/requirements.txt`, `docs/architecture.md`, `docs/database.md`, `README.md`, plus the empty monorepo folders.

Known limitations: no application code yet; package versions in `requirements.txt` are lower bounds and have not been install-tested here; no scheme data has been collected or verified yet.

Next step: **Phase 2** – FastAPI skeleton, config, SQLAlchemy models, first Alembic migration, and the seed loader.
