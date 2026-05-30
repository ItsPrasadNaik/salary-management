# Requirements Document — Salary Management Tool

**Date:** 2026-05-31  
**Author:** Prasad Naik  
**Version:** 1.0

---

## Goal

Replace ACME org's Excel-based salary tracking with a web application that lets the HR Manager manage salary data for 10,000 employees across multiple countries and quickly answer questions about how the organisation pays people.

---

## User Persona

**HR Manager** — responsible for maintaining accurate employee records, benchmarking compensation, and reporting to leadership. Spends significant time in Excel today; expects the tool to be faster and less error-prone. Not a developer.

---

## Scope & Features

### In Scope

#### Employee Management
- **Add** a new employee (full name, job title, department, country, salary, currency, employment type, hire date, years of experience, email)
- **View** a paginated, searchable list of all employees
- **Edit** any employee's details inline (modal form)
- **Remove** an employee (soft delete — preserves audit trail)
- **Filter** the list by country, department, and employment type simultaneously
- **Search** by name, email, or job title

#### Salary Insights
- **Country overview** — headcount, minimum, average, and maximum salary per country
- **Job title breakdown per country** — average salary per role within a selected country (core HR benchmarking question)
- **Department breakdown** — headcount and salary stats per department
- **Top 10 earners** — ranked list with name, title, department, country, salary
- **Salary distribution** — histogram showing how many employees fall into each salary band
- **Employment type split** — headcount and average salary by Full-time / Part-time / Contract / Intern

#### Data Seeding
- Script that inserts 10,000 realistic employees in under 3 seconds using bulk insert
- Idempotent: safely re-runnable without duplicate errors

---

## Deliberately Left Out

| Feature | Reason |
|---|---|
| **Authentication / RBAC** | Adds significant complexity. No multi-user or permission requirement stated. Can be layered on later with an identity provider. |
| **Multi-currency normalisation (FX conversion)** | Requires live exchange-rate data (external API + staleness risk). Salaries are stored in their local currency, which is accurate. Comparing USD with INR is an HR policy decision, not a technical one. |
| **Bulk CSV import** | The seed script covers initial data load; individual CRUD covers ongoing maintenance. Import adds UI complexity and error-handling scope not required by the brief. |
| **Audit log / change history** | Soft delete preserves the record; full change history (who changed what, when) requires an events table and is not called out in requirements. |
| **Export to CSV / PDF** | Not requested. HR can screenshot or copy from the table for now. |
| **Email / notification system** | No workflow triggers mentioned. Out of scope. |
| **Salary forecasting / analytics** | Nice-to-have but speculative. The brief asks for descriptive statistics (min/max/avg), not predictive. |
| **Hard delete** | Chose soft delete (`is_active` flag) for audit compliance — HR systems should not permanently erase employee records. |
| **Pagination on Insights charts** | Charts visualise aggregated data (10–12 groups max); pagination would add complexity with no usability benefit at this scale. |

---

## Non-Functional Requirements

| Concern | Decision |
|---|---|
| **Performance** | Server-side pagination (≤100 rows per request). All insight queries use indexed columns and GROUP BY — no full table scan in the hot path. |
| **Data integrity** | Unique email constraint at DB level. Salary validated > 0 at API layer (Pydantic). Employment type validated against allowlist. |
| **Maintainability** | SQLite now; swap to PostgreSQL by changing `DATABASE_URL` env var. No SQLite-specific SQL used. |
| **Test strategy** | 61 unit + integration tests, all in-memory SQLite (no mocks of the DB layer). Tests run in < 0.5 seconds. |

---

## Out of Scope Rationale Summary

The core value for an HR Manager is: *"Can I find an employee and update their salary? Can I see how we pay people across countries and roles?"* Everything in scope answers those two questions directly. Everything out of scope either requires external dependencies (FX rates, auth providers), duplicates existing functionality (CSV import vs. seed script), or adds speculative value not grounded in the stated problem.