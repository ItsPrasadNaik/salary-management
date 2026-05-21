# AI Tool Usage — Prompts & Approach

## Tools Used

- **Claude Code (claude-sonnet-4-6)** — primary agentic coding assistant running in VS Code extension

## How AI Was Used

AI was used as a **pair programmer**, not a code generator. The engineering decisions (architecture, schema, test cases, edge cases) were made by the developer; AI was used to accelerate implementation of those decisions.

### Phase 1: Planning

**Prompt used:**
> "I'm building a salary management tool for 10,000 employees. HR Manager is the user. Requirements: CRUD employees with full name, job title, country, salary. Salary insights: min/max/avg by country, avg salary by job title in a country. Backend: Python/FastAPI + SQLite. Frontend: React. What are the key design questions I should answer before coding?"

**What AI contributed:** Surfaced the soft-delete vs hard-delete question, multi-currency complexity, and the full_name redundancy trade-off.

**What I decided:** Soft delete, skip FX normalization, store full_name for search performance.

---

### Phase 2: Test Design (TDD Red Phase)

**Prompt used:**
> "Write pytest tests for an Employee CRUD module. Use in-memory SQLite + SQLAlchemy. Tests should cover: create with valid data, create with missing required fields, get by ID (found/not found), update fields, soft delete, list with pagination, search by name, filter by country. Follow Arrange-Act-Assert pattern. Do NOT write the implementation yet."

**What AI contributed:** Test structure and fixture pattern using `conftest.py`.

**What I reviewed:** Ensured edge cases were covered (duplicate email, invalid salary, empty results).

---

### Phase 3: Implementation (TDD Green Phase)

**Prompt used:**
> "Now implement the CRUD functions in crud.py to make these tests pass. Use SQLAlchemy 2.0 style (select() instead of query()). Include proper indexes on country, job_title, department, full_name."

**What AI contributed:** SQLAlchemy 2.0 syntax, composite index declaration, bulk insert pattern for seed script.

**What I reviewed:** Verified the bulk insert uses `execute(insert(Employee), [...])` rather than individual adds, checked index placement.

---

### Phase 4: Insights Queries

**Prompt used:**
> "Write SQLAlchemy queries for salary insights: group by country with count/min/max/avg, group by job_title within a country, group by department, top N earners, salary distribution into bands. Return plain dicts, not ORM objects."

**What AI contributed:** `func.min/max/avg` with `group_by`, `._asdict()` pattern for named tuples.

**What I reviewed:** Confirmed the salary distribution banding logic handles edge cases (salary exactly at band boundary).

---

### Phase 5: Frontend Components

**Prompt used:**
> "Build a React + TypeScript + Ant Design employee table page with: search input, country/department filters, paginated table, add/edit modal with form validation. Use TanStack Query for data fetching. The API base URL is configurable via VITE_API_URL env var."

**What AI contributed:** Component structure, Ant Design Form + Table patterns, React Query mutation patterns.

**What I reviewed:** Form validation rules, modal open/close state management, query invalidation after mutations.

---

## AI Limitations Encountered

1. **SQLAlchemy 2.0 vs 1.x**: AI initially generated 1.x style (`session.query()`). Corrected to use `select()` statement style.
2. **Ant Design v5 breaking changes**: AI used v4 `message.success()` API. Updated to v5 `App.useApp()` hook pattern.
3. **Bulk insert syntax**: Initial suggestion used individual `session.add()` in a loop. Corrected to use `session.execute(insert(Model), [...])` for performance.

## Key Principle Maintained

> AI accelerates typing, not thinking. Every design decision in this codebase was made by the developer and then implemented (sometimes with AI assistance). Tests were designed before implementation to ensure the AI-generated code actually solves the problem.
