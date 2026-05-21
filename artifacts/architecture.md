# Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        Browser (React)                       │
│  ┌─────────────────────┐   ┌─────────────────────────────┐  │
│  │   Employees Page    │   │       Insights Page          │  │
│  │  - Table + Search   │   │  - Overview Cards            │  │
│  │  - Add/Edit/Delete  │   │  - Country Stats Table       │  │
│  │  - Filter by        │   │  - Salary Charts             │  │
│  │    country/dept     │   │  - Top Earners               │  │
│  └────────┬────────────┘   └──────────┬──────────────────┘  │
│           │  TanStack Query (HTTP)    │                      │
└───────────┼──────────────────────────┼──────────────────────┘
            │                          │
            ▼                          ▼
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI (Python)                          │
│  ┌──────────────────────┐  ┌───────────────────────────┐   │
│  │  /api/v1/employees   │  │   /api/v1/insights        │   │
│  │  GET  (paginated)    │  │   /overview               │   │
│  │  POST                │  │   /by-country             │   │
│  │  GET  /{id}          │  │   /by-country/{country}   │   │
│  │  PUT  /{id}          │  │   /by-department          │   │
│  │  DELETE /{id}        │  │   /by-job-title           │   │
│  └──────────┬───────────┘  │   /top-earners            │   │
│             │              │   /salary-distribution    │   │
│             │              └──────────┬────────────────┘   │
│             └──────────┬─────────────┘                     │
│                        │ SQLAlchemy ORM                     │
│  ┌─────────────────────▼──────────────────────────────┐    │
│  │                   crud.py                           │    │
│  │  create_employee | get_employees | update_employee  │    │
│  │  delete_employee | get_country_stats | ...          │    │
│  └─────────────────────┬──────────────────────────────┘    │
└────────────────────────┼──────────────────────────────────  ┘
                         │
                         ▼
            ┌────────────────────────┐
            │   SQLite Database      │
            │   employees table      │
            │   (indexes on:         │
            │     country,           │
            │     job_title,         │
            │     department,        │
            │     full_name)         │
            └────────────────────────┘
```

## Database Schema

```sql
CREATE TABLE employees (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name          VARCHAR(100) NOT NULL,
    last_name           VARCHAR(100) NOT NULL,
    full_name           VARCHAR(200) NOT NULL,       -- indexed for search
    email               VARCHAR(255) UNIQUE NOT NULL,
    job_title           VARCHAR(150) NOT NULL,       -- indexed
    department          VARCHAR(100) NOT NULL,       -- indexed
    country             VARCHAR(100) NOT NULL,       -- indexed
    salary              FLOAT NOT NULL,
    currency            VARCHAR(10) NOT NULL DEFAULT 'USD',
    employment_type     VARCHAR(50) NOT NULL DEFAULT 'Full-time',
    hire_date           DATE NOT NULL,
    years_of_experience FLOAT,
    is_active           BOOLEAN DEFAULT TRUE,        -- indexed
    created_at          DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at          DATETIME
);

-- Composite indexes for insights queries
CREATE INDEX idx_country_job_title ON employees(country, job_title);
CREATE INDEX idx_country_department ON employees(country, department);
```

## Key Design Decisions

### Why FastAPI?
- Native async support (future-proof for high concurrency)
- Auto-generated OpenAPI docs (useful for frontend dev)
- Pydantic integration for request validation
- Python matches JD requirement

### Why SQLite?
- Zero setup, self-contained
- Sufficient for 10k-100k records
- Easy to swap for PostgreSQL via `DATABASE_URL` env var

### Why Ant Design?
- Pre-built Table, Form, Modal, Chart-friendly components
- Saves 40%+ UI development time vs unstyled components
- Professional look that fits an HR tool

### Why TanStack Query (React Query)?
- Server state caching out of the box
- Loading/error states handled declaratively
- Cache invalidation after mutations

## Directory Structure

```
incubyte_project/
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI app entry point
│   │   ├── database.py      # SQLAlchemy engine + session
│   │   ├── models.py        # ORM models
│   │   ├── schemas.py       # Pydantic request/response schemas
│   │   ├── crud.py          # All DB operations
│   │   └── routers/
│   │       ├── employees.py  # Employee CRUD endpoints
│   │       └── insights.py   # Analytics endpoints
│   ├── tests/
│   │   ├── conftest.py       # Shared fixtures (test DB)
│   │   ├── test_models.py    # Model validation tests
│   │   ├── test_crud.py      # CRUD operation tests
│   │   ├── test_insights.py  # Insight calculation tests
│   │   └── test_api.py       # API integration tests
│   └── seed/
│       ├── seed.py           # Bulk insert 10k employees
│       ├── first_names.txt
│       └── last_names.txt
├── frontend/
│   └── src/
│       ├── api/              # API client functions
│       ├── components/       # Reusable UI components
│       ├── pages/            # Page-level components
│       └── types/            # TypeScript interfaces
└── artifacts/                # This directory
```
