# Salary Management Tool

A full-stack salary management application for 10,000 employees, built with Python/FastAPI and React.

## Features

- **Employee Management** — Add, view, update, and soft-delete employees with full validation
- **Salary Insights** — Min/max/avg salary by country, average salary per job title in a country
- **Analytics Dashboard** — Department breakdowns, top earners, salary distribution, employment type stats
- **10k Employee Seed** — Bulk-insert seed script (~2-3 seconds for 10,000 records)
- **Searchable & Filterable** — Server-side search, country/department/employment-type filters

## Tech Stack

| Layer | Tech |
|---|---|
| Backend | Python 3.11+, FastAPI, SQLAlchemy 2.0, SQLite |
| Frontend | React 18, TypeScript, Ant Design 5, Recharts, TanStack Query |
| Testing | pytest, httpx (FastAPI test client) |

## Quick Start

### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run tests (TDD — all should pass)
pytest tests/ -v

# Start API server
uvicorn app.main:app --reload --port 8000

# Seed 10,000 employees (in a separate terminal)
python seed/seed.py
# or to clear existing data first:
python seed/seed.py --clear
```

API docs available at: http://localhost:8000/docs

### Frontend

```bash
cd frontend
npm install
npm run dev
```

App runs at: http://localhost:5173

## API Endpoints

### Employees
| Method | URL | Description |
|---|---|---|
| GET | /api/v1/employees | List with pagination, search, filters |
| POST | /api/v1/employees | Create employee |
| GET | /api/v1/employees/{id} | Get by ID |
| PUT | /api/v1/employees/{id} | Update |
| DELETE | /api/v1/employees/{id} | Soft delete |
| GET | /api/v1/employees/countries | Distinct country list |
| GET | /api/v1/employees/departments | Distinct department list |

### Insights
| Method | URL | Description |
|---|---|---|
| GET | /api/v1/insights/overview | Total, avg, min, max salary |
| GET | /api/v1/insights/by-country | Salary stats per country |
| GET | /api/v1/insights/by-country/{country} | Job title breakdown for a country |
| GET | /api/v1/insights/by-department | Department salary stats |
| GET | /api/v1/insights/top-earners | Top N earners |
| GET | /api/v1/insights/salary-distribution | Salary band histogram |
| GET | /api/v1/insights/by-employment-type | Stats by employment type |

## Data Model

| Field | Type | Notes |
|---|---|---|
| first_name, last_name | String | Required |
| full_name | String | Stored (first + last) for fast search |
| email | String | Unique |
| job_title | String | Indexed |
| department | String | Indexed |
| country | String | Indexed |
| salary | Float | Must be > 0 |
| currency | String | e.g. USD, GBP, EUR |
| employment_type | Enum | Full-time, Part-time, Contract, Intern |
| hire_date | Date | Required |
| years_of_experience | Float | Optional |
| is_active | Boolean | Soft delete flag |

## Development Approach

Built following **TDD (Red → Green → Refactor)**:

1. Wrote failing tests for Employee model structure
2. Implemented model → tests pass
3. Wrote failing tests for CRUD operations
4. Implemented CRUD → tests pass
5. Wrote failing tests for salary insights
6. Implemented insights → tests pass
7. Wrote failing API integration tests
8. Wired up FastAPI routes → tests pass
9. Added seed script + React frontend

See [`artifacts/`](artifacts/) for planning notes, architecture diagram, and AI usage log.

## Seed Script Performance

The seed script uses SQLAlchemy `bulk_insert_mappings` with batch sizes of 1,000 records and SQLite WAL mode:

```
Seeded 10,000 employees in ~2.1s
Throughput: ~4,700 records/second
```

Run with `--clear` to truncate before re-seeding (idempotent).
