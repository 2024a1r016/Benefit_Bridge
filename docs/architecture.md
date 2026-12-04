# Architecture – AI-Powered Citizen Benefit and Opportunity Navigator

> Status: **Phase 1 design document.** Nothing described here as "implemented" exists yet beyond the repository scaffold. Later phases implement each part and update this file.

## 1. Architecture in one paragraph

A **Next.js (TypeScript)** single-page-style frontend talks over **REST/JSON** to a **FastAPI** backend. The backend owns all business logic: authentication, profile management, scheme CRUD, a **deterministic eligibility engine**, a **hybrid search/recommendation pipeline** (SQL filters + keyword search + pgvector semantic search), and a **RAG chat service**. All persistent state lives in **PostgreSQL** (with the **pgvector** extension for embeddings). An LLM is *optional*: every AI feature has a working non-LLM fallback, and the LLM is never allowed to decide eligibility.

**Key design principle:** *the LLM explains; Python rules decide.* Eligibility status is computed by deterministic code from structured rules. AI-generated text is only ever a wording layer over retrieved, verified records.

## 2. Architecture diagram

```mermaid
flowchart TB
    subgraph Client["Browser"]
        UI["Next.js + React + TypeScript<br/>Tailwind, shadcn/ui, RHF + Zod, Recharts"]
    end

    subgraph API["FastAPI Backend  (/api/v1)"]
        direction TB
        MW["Middleware: CORS, rate limit, error handler"]
        AUTH["Auth & RBAC<br/>(JWT, bcrypt)"]
        ROUTES["API routers<br/>auth, profile, schemes, recommendations,<br/>saved, applications, chat, admin"]
        SVC["Services layer<br/>(business logic)"]
        ELIG["Eligibility Engine<br/>(deterministic, pure Python)"]
        SEARCH["Search & Ranking<br/>(filters + keyword + semantic)"]
        RAG["RAG / Chat service"]
        EMB["Embedding service<br/>(sentence-transformers)"]
        LLM["LLM adapter<br/>(optional; fallback = template answer)"]
        REPO["Repositories (SQLAlchemy)"]
    end

    subgraph DB["PostgreSQL 16 + pgvector"]
        T[("users, citizen_profiles, schemes,<br/>eligibility_rules, scheme_documents,<br/>scheme_sources, scheme_embeddings,<br/>saved_schemes, application_tracking,<br/>chat_sessions, chat_messages, audit/usage")]
    end

    EXT["Optional external LLM API"]
    SEEDS["data/seed/*.json + seed script<br/>(verified vs demo flagged)"]

    UI -->|"HTTPS JSON + Bearer token"| MW --> AUTH --> ROUTES --> SVC
    SVC --> ELIG
    SVC --> SEARCH
    SVC --> RAG
    SEARCH --> EMB
    RAG --> SEARCH
    RAG --> LLM
    LLM -.->|"only if LLM_PROVIDER set"| EXT
    SVC --> REPO --> T
    EMB --> T
    SEEDS -->|"scripts/seed.py"| T
```

## 3. Layered backend design

| Layer | Folder | Responsibility | May depend on |
|---|---|---|---|
| API / routers | `app/api/` | HTTP concerns only: parse request, call a service, shape the response | schemas, services, core deps |
| Schemas | `app/schemas/` | Pydantic request/response models (validation) | – |
| Services | `app/services/` | Business logic and orchestration (profile, schemes, recommendations, saved, applications, chat, admin stats) | repositories, ai, eligibility |
| Eligibility | `app/services/eligibility.py` | **Pure functions**: `(profile, rules) -> EligibilityResult`. No DB, no network. Easy to unit-test | schemas only |
| AI | `app/ai/` | embeddings, vector retrieval, ranking helpers, LLM adapter, RAG prompt builder | repositories |
| Repositories | `app/repositories/` | All SQLAlchemy queries; nothing else touches the DB session | models |
| Models | `app/models/` | SQLAlchemy ORM tables | – |
| Core | `app/core/` | config (pydantic-settings), security (hashing, JWT), dependencies, errors, rate limiting | – |
| DB | `app/db/` | engine, session factory, base class | – |

Rule: **routers never contain business logic; services never build HTTP responses; only repositories talk to the DB.** This keeps the code explainable in a viva ("where is X decided?" has one answer).

## 4. Proposed folder structure

```
citizen-benefit-navigator/
├── docker-compose.yml          # PostgreSQL 16 + pgvector
├── .env.example
├── .gitignore
├── README.md
├── docs/
│   ├── architecture.md         # this file
│   ├── database.md             # tables & relationships
│   ├── api.md                  # final API contract (Phase 4+)
│   └── viva.md                 # demo script + viva Q&A (Phase 10)
├── data/
│   └── seed/
│       ├── schemes.json        # 50+ records, each with verification_status
│       └── README.md           # how to verify/update records
├── backend/
│   ├── requirements.txt
│   ├── alembic.ini
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/           # migration files
│   ├── scripts/
│   │   ├── seed.py             # load schemes + build embeddings
│   │   ├── create_admin.py
│   │   └── reset_db.py         # safe local reset (refuses non-local DBs)
│   └── app/
│       ├── main.py             # FastAPI app factory, routers, middleware
│       ├── core/               # config.py, security.py, deps.py, errors.py, ratelimit.py
│       ├── db/                 # base.py, session.py
│       ├── models/             # user.py, profile.py, scheme.py, ...
│       ├── schemas/            # Pydantic models
│       ├── repositories/       # DB access
│       ├── services/           # business logic + eligibility.py
│       ├── ai/                 # embeddings.py, retrieval.py, ranking.py, llm.py, rag.py
│       ├── api/
│       │   └── v1/             # auth.py, profile.py, schemes.py, recommendations.py,
│       │                       # saved.py, applications.py, chat.py, admin.py
│       └── tests/              # pytest suites + fixtures
└── frontend/
    ├── package.json
    ├── app/                    # Next.js App Router pages (13 required pages)
    │   ├── (public)/           # landing, login, register, privacy
    │   ├── (user)/             # dashboard, profile, discover, schemes/[id],
    │   │                       # eligibility, assistant, saved, applications
    │   └── admin/              # dashboard, schemes list/new/edit
    ├── components/             # ui/ (shadcn), layout/, schemes/, forms/, charts/
    ├── hooks/                  # useAuth, useSchemes, ...
    ├── lib/                    # api client, auth helpers, zod schemas
    ├── types/                  # TS types mirroring backend schemas
    ├── public/
    └── tests/                  # Vitest + React Testing Library
```

## 5. Frontend → backend request flow

Example: user opens **Discover** and searches *"scholarships for undergraduate students in Jammu and Kashmir"*.

```mermaid
sequenceDiagram
    autonumber
    participant U as User (browser)
    participant FE as Next.js page
    participant API as FastAPI router
    participant SVC as Recommendation service
    participant DB as PostgreSQL + pgvector

    U->>FE: Types query, selects filters
    FE->>FE: Validate with Zod
    FE->>API: POST /api/v1/recommendations (Bearer JWT)
    API->>API: Verify JWT, rate-limit, validate body (Pydantic)
    API->>SVC: recommend(user_id, query, filters)
    SVC->>DB: Load citizen_profile (own rows only)
    SVC->>DB: SQL filter candidates + vector similarity search
    DB-->>SVC: Candidate schemes + rules
    SVC->>SVC: Run eligibility engine per candidate
    SVC->>SVC: Rank (relevance + eligibility evidence)
    SVC-->>API: Ranked results with reasons
    API-->>FE: 200 JSON (typed response)
    FE-->>U: Cards with eligibility badge, reasons, missing info, official links
```

Cross-cutting rules: every call carries `Authorization: Bearer <token>`; errors use one JSON shape `{ "error": { "code", "message", "details" } }`; list endpoints are paginated (`page`, `page_size`).

**Token storage decision (to confirm in Phase 3):** for a student project we use a short-lived JWT access token returned by `/auth/login` and sent as a Bearer header. The frontend keeps it in memory plus `sessionStorage`. Trade-off: simpler than httpOnly-cookie sessions but more exposed to XSS; we mitigate with React's default escaping, no `dangerouslySetInnerHTML`, and a strict CSP. Switching to httpOnly cookies is documented as future scope.

## 6. AI recommendation and eligibility workflow

```mermaid
flowchart LR
    Q["User query + filters + profile"] --> P["1. Query interpretation<br/>(rules; optional LLM → structured filters)"]
    P --> R1["2a. Structured SQL filters<br/>(state, category, level)"]
    P --> R2["2b. Semantic search<br/>(pgvector cosine similarity)"]
    R1 --> M["3. Merge candidates"]
    R2 --> M
    M --> E["4. Eligibility engine<br/>(deterministic rules)"]
    E --> S["5. Ranking<br/>(defined relevance score)"]
    S --> X["6. Explanation builder<br/>(template; optional LLM rewrite)"]
    X --> OUT["Results: status, reasons,<br/>missing info, documents, official links"]
```

### Eligibility engine contract

Each scheme has zero or more structured **eligibility rules** (rows in `eligibility_rules`): `field`, `operator`, `value`, plus `is_verified`. Evaluating one rule against a profile yields one of:

| Rule outcome | Meaning |
|---|---|
| `MET` | Profile value known and satisfies the rule |
| `NOT_MET` | Profile value known and violates the rule |
| `UNKNOWN` | Profile value missing (never counted as met, never counted as failed) |

Combining outcomes into the scheme-level status (the four statuses required by the brief):

1. Scheme has **no rules**, or its rules are flagged unverified/incomplete → `CANNOT_DETERMINE`.
2. Any **mandatory** rule is `NOT_MET` → `LIKELY_INELIGIBLE`.
3. Else if any mandatory rule is `UNKNOWN` → `POTENTIALLY_ELIGIBLE` (lists exactly which data is missing).
4. Else (all mandatory rules `MET`) → `APPEARS_ELIGIBLE`.

Boundary behaviour is explicit and tested: age/income limits are **inclusive** unless a rule's operator says otherwise (`lt` vs `lte`), and income uses the *upper bound of the user's chosen range* so we never over-claim eligibility. Output always carries the disclaimer that this is informational and not an official decision.

### Ranking score (defined meaning)

`relevance_score` (0–100) is a **ranking aid only**, not a probability of eligibility. Planned weights (documented and unit-tested in Phase 6):

| Component | Weight |
|---|---|
| Eligibility evidence (appears eligible > potentially > cannot determine > ineligible) | 40 |
| Semantic/keyword similarity to the query | 30 |
| Match with user-selected interest categories | 20 |
| State fit (state-specific scheme for the user's state, or central scheme) | 10 |

The UI labels it "Relevance" (not "Eligibility chance") and shows the components on hover.

### RAG chat workflow

1. Embed the question → retrieve top-k scheme chunks (pgvector); fall back to keyword search if embeddings are disabled.
2. Optionally attach the user's profile summary (never raw sensitive fields unless needed).
3. Build a prompt containing **only** retrieved chunks + instruction "answer only from the evidence; say when unknown".
4. If `LLM_PROVIDER=none` or the call fails → return a **template answer** composed directly from the retrieved fields (documents, steps, URLs).
5. Response always includes `sources: [{scheme_id, name, url, verification_status}]`. If retrieval returns nothing relevant → "I couldn't find this in the scheme database."

## 7. Which parts are AI vs deterministic

| Component | Type | Notes |
|---|---|---|
| Eligibility status & reasons | **Deterministic** | Pure Python rules; the LLM can never change it |
| Structured filters, pagination, auth, CRUD | Deterministic | Standard backend logic |
| Semantic scheme search | **AI/ML** | Sentence-transformer embeddings + pgvector cosine similarity |
| Query interpretation | Hybrid | Rule/keyword parser by default; optional LLM extraction |
| Ranking | Deterministic formula over ML similarity | Transparent weights |
| Chat answers | **AI (RAG)** | LLM optional; template fallback |
| Explanations | Template by default, optional LLM paraphrase | Grounded in the stored record |

## 8. Major technical risks (and mitigations)

| # | Risk | Impact | Mitigation |
|---|---|---|---|
| 1 | **Data accuracy.** I cannot browse government portals reliably from this environment, and eligibility rules change. | Wrong advice to citizens; credibility loss | Seed file has a mandatory `verification_status` (`verified` / `needs_verification` / `demo`). Only schemes *you* check against official URLs may be marked `verified`. UI shows a visible badge. Phase 4 includes a checklist/script to speed up verification. I will not invent URLs, amounts or deadlines; unknown fields stay `null`. |
| 2 | **Heavy ML dependency on Windows** (`torch` download ~GBs, slow install). | Setup friction | `EMBEDDING_PROVIDER=none` mode works without it; `requirements-ml.txt` split may be introduced; CPU-only torch wheel instructions in README. |
| 3 | **pgvector availability.** Native Windows Postgres lacks it by default. | Migration fails | Use the `pgvector/pgvector:pg16` Docker image (already in compose). Fallback: store vectors as `float[]` and compute cosine in Python (documented). |
| 4 | **Scope creep** (13 pages + admin + AI + tests). | Unfinished project | Phased plan; core end-to-end first; AI extras last. |
| 5 | **Auth/security mistakes** (token handling, CORS, role checks). | Data leakage | Backend-enforced ownership checks on every user resource; cross-user tests; admin role checked in a dependency. |
| 6 | **LLM hallucination.** | Fabricated policies | Retrieval-only context, mandatory sources, template fallback, no LLM involvement in eligibility. |
| 7 | **Privacy of sensitive fields** (income, disability). | Misuse | Optional fields, "why we ask" text, delete-profile endpoint, no sensitive data in logs or LLM prompts unless required. |
| 8 | **Testing environment limits.** I can run backend code in my sandbox only if dependencies/Postgres can be installed; frontend flows need a browser. | Unverified claims | I will state exactly what I ran vs what you must run. Nothing is called "tested" unless executed. |

## 9. Development plan for two students

Assuming ~12 weeks, ~8–10 hrs/week each. Suggested split: **Student A = backend/AI**, **Student B = frontend/data**, swapping reviews each phase so both can defend everything.

| Weeks | Phase | Student A | Student B |
|---|---|---|---|
| 1 | 1 – Architecture & setup | Docker, venv, repo | Install Node, Next.js scaffold, read design docs |
| 2 | 2 – DB & models | Models, Alembic, seed loader | Start collecting/verifying scheme data |
| 3 | 3 – Auth & profile | Auth, RBAC, profile API | Login/register/profile forms |
| 4–5 | 4 – Schemes & search | CRUD, filters, pagination | Discover + detail pages; verify 20+ schemes |
| 5–6 | 5 – Eligibility engine | Engine + tests | Rules authoring for seed data; eligibility UI |
| 7–8 | 6 – Recommendations & embeddings | pgvector, ranking | Dashboard + recommendation cards |
| 8–9 | 7–8 – Frontend integration | Saved/tracking APIs | Dashboard, saved, tracking pages |
| 10 | 9 – Chat & admin | RAG service | Chat UI, admin screens |
| 11 | 10 – Testing & docs | Backend tests | Frontend tests, README, screenshots |
| 12 | Demo prep | Viva rehearsal | Viva rehearsal |

## 10. Windows prerequisites

Install these once (all free). Commands run in **PowerShell**.

| Tool | Version | Check command |
|---|---|---|
| Git | latest | `git --version` |
| Python | 3.11 or 3.12 (64-bit; tick "Add to PATH") | `python --version` |
| Node.js LTS | 20.x or 22.x (includes npm) | `node --version` ; `npm --version` |
| Docker Desktop | latest (WSL2 backend enabled) | `docker --version` ; `docker compose version` |
| VS Code | latest | – |
| VS Code extensions | Python, Pylance, ESLint, Tailwind CSS IntelliSense | – |

Notes: Docker Desktop needs virtualization enabled in BIOS and WSL2 (`wsl --install` in an admin PowerShell, then reboot). If Docker is not possible on your college machines, tell me and I will switch to a native PostgreSQL install with the `float[]` vector fallback.
