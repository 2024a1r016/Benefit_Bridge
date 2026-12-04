# Database Design

> Status: **Phase 1 design.** The SQLAlchemy models and Alembic migration that implement this arrive in Phase 2. Column lists below are the intended schema and may be refined there (any change will be noted).

PostgreSQL 16 + `pgvector`. All primary keys are UUIDs (`gen_random_uuid()`), all tables have `created_at`, and mutable tables also have `updated_at`.

## 1. Entity-relationship diagram

```mermaid
erDiagram
    users ||--o| citizen_profiles : "has one"
    users ||--o{ saved_schemes : saves
    users ||--o{ application_tracking : tracks
    users ||--o{ chat_sessions : opens
    users ||--o{ recently_viewed : views
    schemes ||--o{ eligibility_rules : "defined by"
    schemes ||--o{ scheme_documents : requires
    schemes ||--o{ scheme_sources : "cited by"
    schemes ||--o{ scheme_embeddings : "embedded as"
    schemes ||--o{ saved_schemes : "saved in"
    schemes ||--o{ application_tracking : "tracked in"
    schemes ||--o{ recently_viewed : "viewed in"
    chat_sessions ||--o{ chat_messages : contains

    users {
        uuid id PK
        string email UK
        string password_hash
        string full_name
        enum role "citizen | admin"
        bool is_active
        timestamptz created_at
    }
    citizen_profiles {
        uuid id PK
        uuid user_id FK,UK
        date date_of_birth
        string state
        string district
        enum income_range
        enum education_level
        enum employment_status
        bool is_student
        int household_size
        string gender
        bool has_disability
        text_array interests
        jsonb other_circumstances
    }
    schemes {
        uuid id PK
        string slug UK
        string name
        text short_description
        text detailed_benefits
        enum category
        string implementing_authority
        enum level "central | state"
        text_array applicable_states
        text application_procedure
        string official_info_url
        string official_apply_url
        date last_verified_on
        enum verification_status "verified | needs_verification | demo"
        string data_source
        bool is_active
    }
    eligibility_rules {
        uuid id PK
        uuid scheme_id FK
        string field
        string operator
        jsonb value
        bool is_mandatory
        string description
        bool is_verified
    }
    scheme_documents {
        uuid id PK
        uuid scheme_id FK
        string document_name
        bool is_mandatory
        text notes
    }
    scheme_sources {
        uuid id PK
        uuid scheme_id FK
        string title
        string url
        enum source_type "official_portal | gazette | pdf | other"
        date retrieved_on
    }
    scheme_embeddings {
        uuid id PK
        uuid scheme_id FK
        int chunk_index
        text chunk_text
        vector embedding "dimension 384"
        string model_name
        string content_hash
    }
    saved_schemes {
        uuid id PK
        uuid user_id FK
        uuid scheme_id FK
        timestamptz saved_at
    }
    application_tracking {
        uuid id PK
        uuid user_id FK
        uuid scheme_id FK
        enum status "interested | preparing_documents | applied | closed"
        text notes
        date applied_on
    }
    chat_sessions {
        uuid id PK
        uuid user_id FK
        timestamptz created_at
    }
    chat_messages {
        uuid id PK
        uuid session_id FK
        enum role "user | assistant"
        text content
        jsonb sources
        timestamptz created_at
    }
    recently_viewed {
        uuid id PK
        uuid user_id FK
        uuid scheme_id FK
        timestamptz viewed_at
    }
```

## 2. Purpose of each table

| Table | Purpose | Key constraints / indexes |
|---|---|---|
| `users` | Login identity and role. Passwords stored only as bcrypt hashes. Admin authorization uses `role`, enforced on the backend. | `UNIQUE(email)` (stored lowercase); index on `role` |
| `citizen_profiles` | One optional, voluntary profile per user. Sensitive fields (`income_range`, `has_disability`, `gender`) are nullable. Deleting a profile removes this row only; the account stays. | `UNIQUE(user_id)`, FK `ON DELETE CASCADE`; `CHECK(household_size > 0)` |
| `schemes` | One row per government scheme: descriptive text, authority, level, states, links, and **verification status**. | `UNIQUE(slug)`; indexes on `category`, `level`, `verification_status`, GIN on `applicable_states`; optional full-text GIN index on name+description |
| `eligibility_rules` | Machine-evaluable criteria, one row per condition, so rules can be edited without code changes. `field` ∈ {`age`, `state`, `income_max`, `education_level`, `employment_status`, `is_student`, `gender`, `has_disability`, …}; `operator` ∈ {`eq`, `in`, `lte`, `gte`, `lt`, `gt`, `between`}; `value` is JSONB because its shape depends on the operator (genuine flexible data). | FK `ON DELETE CASCADE`; index on `scheme_id` |
| `scheme_documents` | Documents a citizen must prepare. Separate table so they can be listed, checked off, and edited individually. | FK cascade; index on `scheme_id` |
| `scheme_sources` | Official URLs/documents the record was derived from, with retrieval date. Supports the "no invented data" rule and the verification workflow. | FK cascade; index on `scheme_id` |
| `scheme_embeddings` | Text chunks and their vectors for semantic search/RAG. Rebuilt when a scheme changes (detected via `content_hash`). | HNSW or IVFFlat index on `embedding vector_cosine_ops`; `UNIQUE(scheme_id, chunk_index)` |
| `saved_schemes` | User's shortlist. | `UNIQUE(user_id, scheme_id)`; FKs cascade |
| `application_tracking` | Personal status tracker (not an actual submission). | `UNIQUE(user_id, scheme_id)`; index on `(user_id, status)` |
| `chat_sessions` / `chat_messages` | Persisted assistant conversations (optional feature; may be disabled to reduce stored data). `sources` JSONB stores the cited schemes per answer. | index on `(session_id, created_at)` |
| `recently_viewed` | Feeds the dashboard's "recently viewed" widget from real data. | `UNIQUE(user_id, scheme_id)` updated via upsert; index on `(user_id, viewed_at DESC)` |

*Admin roles:* a simple `role` enum on `users` is enough for this project, and avoids a separate permissions table. Documented trade-off: no fine-grained permissions.

## 3. Relationship explanation

- **users ↔ citizen_profiles** is one-to-one: the profile is the user's optional input to eligibility.
- **schemes → eligibility_rules / scheme_documents / scheme_sources / scheme_embeddings** are one-to-many "child" tables. Deleting a scheme cascades; admins normally soft-delete via `is_active = false` so users' saved items do not vanish unexpectedly.
- **users ↔ schemes** is many-to-many through two association tables with extra data: `saved_schemes` (shortlist) and `application_tracking` (status + notes).
- **chat_sessions → chat_messages** is one-to-many; sessions belong to one user, and all queries filter by `user_id` to prevent cross-user reads.

## 4. Where JSONB is (and is not) used

Used for: `eligibility_rules.value` (shape varies by operator), `citizen_profiles.other_circumstances` (open-ended household circumstances such as "widow", "farmer with <2 ha land"), `chat_messages.sources`.
Not used for: scheme names, categories, states, URLs, statuses, or anything that is queried/filtered frequently — those are proper columns.

## 5. Data integrity and verification rules

- `verification_status` has no default of `verified`; the seed loader refuses to mark a record `verified` unless it has `last_verified_on` and at least one `scheme_sources` URL.
- Unknown facts (amount, deadline, URL) are stored as `NULL`, never guessed.
- Writes that touch several tables (create scheme + rules + documents + sources; regenerate embeddings) run in a **single transaction**.

## 6. Local reset procedure (Phase 2 will provide the script)

`backend/scripts/reset_db.py` will: (1) refuse to run unless `DATABASE_URL` host is `localhost`/`127.0.0.1`, (2) drop and recreate the `public` schema, (3) re-enable `pgvector`, (4) run `alembic upgrade head`, (5) optionally run the seed script. Manual alternative with Docker: `docker compose down -v` then `docker compose up -d`.
