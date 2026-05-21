# Planning Notes — Salary Management Tool

## Problem Understanding

Build a salary management tool for 10,000 employees with CRUD and analytics, targeting an HR Manager persona.

## Key Questions Answered Before Coding

1. **Scale**: 10,000 employees is a small-medium dataset. SQLite with proper indexing is sufficient; no need for a distributed DB.
2. **Performance concern**: Seeding 10,000 records must be fast. Decision: batch bulk inserts.
3. **Currency**: Global org → store salary in numeric form + currency code. Insights show as-is (normalizing to USD would require FX rates, which adds complexity without clear requirement).
4. **Soft vs hard delete**: Chose soft delete (`is_active` flag) — HR systems rarely permanently delete records for audit trail.
5. **UI complexity**: HR managers are not engineers. Chose Ant Design — polished, accessible, consistent out of the box.

## Feature Priority (MoSCoW)

**Must Have**
- CRUD employees (full name, job title, country, salary + extra fields)
- Country salary stats: min, max, avg
- Average salary per job title in a country

**Should Have**
- Pagination + search/filter on employee list
- Department-level salary insights
- Top earners leaderboard
- Salary distribution bands

**Could Have**
- Charts for visual comparison
- Employment type breakdown
- Hiring trend by year

**Won't Have (for now)**
- Multi-currency normalization (requires live FX rates)
- Role-based access control
- Export to CSV

## Data Model Decisions

| Field | Decision | Reason |
|---|---|---|
| `full_name` | Stored (redundant) | Fast full-text search without re-computing |
| `email` | Required, unique | Natural unique identifier for employees |
| `department` | Required | Enables department-level salary insights |
| `employment_type` | Required | Part-time/contract affects salary comparisons |
| `hire_date` | Required | Enables tenure and hiring trend analysis |
| `years_of_experience` | Optional | Useful for salary benchmarking; not always known at hire |
| `currency` | Required | Multi-country org needs currency context |
| `is_active` | Default true | Soft delete for audit compliance |

## TDD Strategy

Follow Red → Green → Refactor strictly:

1. **RED**: Write failing tests for Employee model validation
2. **GREEN**: Implement model with required constraints
3. **RED**: Write failing tests for CRUD operations  
4. **GREEN**: Implement CRUD functions
5. **RED**: Write failing tests for salary insight calculations
6. **GREEN**: Implement insights queries
7. **RED**: Write failing API integration tests
8. **GREEN**: Wire up FastAPI routes
9. **FEAT**: Add seed script, frontend

## Performance Considerations for Seed Script

- Batch insert in chunks of 1,000 records
- Use SQLAlchemy `bulk_insert_mappings` (bypasses ORM overhead)
- Wrap in single transaction
- Enable SQLite WAL mode for better write concurrency
- Target: < 5 seconds for 10,000 records
