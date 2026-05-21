"""
Seed script — inserts 10,000 employees using bulk inserts for performance.

Idempotent: automatically clears existing employees before re-seeding,
so engineers can run this script repeatedly without errors.

Usage:
    cd backend
    python seed/seed.py                  # seed 10,000 employees
    python seed/seed.py --count 500      # seed a different count
"""
import argparse
import os
import random
import sys
import time
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, delete, func, select, text
from sqlalchemy.orm import Session

from app.database import Base
from app.models import Employee

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./salary_management.db")

SEED_DIR = Path(__file__).parent

COUNTRIES = [
    "United States", "United Kingdom", "Germany", "France", "Canada",
    "Australia", "India", "Singapore", "Japan", "Brazil",
]

COUNTRY_SALARY_RANGE = {
    "United States":  (55000, 260000),
    "United Kingdom": (35000, 180000),
    "Germany":        (40000, 170000),
    "France":         (35000, 155000),
    "Canada":         (45000, 210000),
    "Australia":      (50000, 200000),
    "India":          (8000,  65000),
    "Singapore":      (45000, 210000),
    "Japan":          (30000, 160000),
    "Brazil":         (10000, 75000),
}

DEPARTMENTS = [
    "Engineering", "Data Science", "Product", "Finance", "HR",
    "Marketing", "Operations", "Sales", "Customer Success", "Design",
    "Quality Assurance", "Legal",
]

JOB_TITLES_BY_DEPT = {
    "Engineering": [
        "Junior Software Engineer", "Software Engineer", "Senior Software Engineer",
        "Principal Engineer", "Engineering Manager", "VP Engineering",
    ],
    "Data Science": [
        "Data Analyst", "Data Scientist", "Senior Data Scientist",
        "ML Engineer", "Data Science Manager",
    ],
    "Product": [
        "Associate Product Manager", "Product Manager", "Senior Product Manager",
        "Principal PM", "VP Product",
    ],
    "Finance": [
        "Financial Analyst", "Senior Financial Analyst", "Finance Manager",
        "Controller", "CFO",
    ],
    "HR": [
        "HR Coordinator", "HR Business Partner", "HR Manager",
        "Talent Acquisition Specialist", "Chief People Officer",
    ],
    "Marketing": [
        "Marketing Coordinator", "Marketing Manager", "Senior Marketing Manager",
        "Growth Manager", "CMO",
    ],
    "Operations": [
        "Operations Analyst", "Operations Manager", "Senior Operations Manager",
        "Director of Operations", "COO",
    ],
    "Sales": [
        "Sales Representative", "Account Executive", "Senior Account Executive",
        "Sales Manager", "VP Sales",
    ],
    "Customer Success": [
        "Customer Success Associate", "Customer Success Manager",
        "Senior CSM", "Director of Customer Success",
    ],
    "Design": [
        "UX Designer", "UI Designer", "Senior UX Designer",
        "Product Designer", "Head of Design",
    ],
    "Quality Assurance": [
        "QA Engineer", "Senior QA Engineer", "QA Lead",
        "QA Manager", "Director of QA",
    ],
    "Legal": [
        "Legal Associate", "Legal Counsel", "Senior Legal Counsel",
        "General Counsel",
    ],
}

TITLE_SALARY_MULTIPLIER = {
    "Junior": 0.65, "Associate": 0.75, "Coordinator": 0.72,
    "Analyst": 0.85, "Representative": 0.80,
    "": 1.0,
    "Senior": 1.30, "Principal": 1.60, "Lead": 1.40,
    "Manager": 1.50, "Director": 1.80, "Head": 1.70,
    "VP": 2.20, "Chief": 2.80, "CFO": 2.80, "CMO": 2.80,
    "COO": 2.80, "CPO": 2.80,
}

CURRENCIES = {
    "United States": "USD", "United Kingdom": "GBP", "Germany": "EUR",
    "France": "EUR", "Canada": "CAD", "Australia": "AUD",
    "India": "INR", "Singapore": "SGD", "Japan": "JPY", "Brazil": "BRL",
}

EMPLOYMENT_TYPES = ["Full-time", "Part-time", "Contract", "Intern"]
EMPLOYMENT_TYPE_WEIGHTS = [70, 10, 15, 5]


def _load_names(filename: str) -> list[str]:
    return [line.strip() for line in (SEED_DIR / filename).read_text().splitlines() if line.strip()]


def _salary_for(country: str, job_title: str) -> float:
    base_min, base_max = COUNTRY_SALARY_RANGE[country]
    base = random.uniform(base_min, base_max)

    multiplier = 1.0
    for keyword, mult in TITLE_SALARY_MULTIPLIER.items():
        if keyword and keyword.lower() in job_title.lower():
            multiplier = mult
            break

    salary = base * multiplier
    salary = max(base_min * 0.5, min(base_max * 1.5, salary))
    return round(salary, -2)  # round to nearest 100


def _random_hire_date() -> date:
    start = date(2015, 1, 1)
    end = date(2024, 12, 31)
    return start + timedelta(days=random.randint(0, (end - start).days))


def generate_employees(first_names: list, last_names: list, count: int) -> list[dict]:
    records = []
    used_emails: set[str] = set()

    for i in range(count):
        first = random.choice(first_names)
        last = random.choice(last_names)
        dept = random.choice(DEPARTMENTS)
        job_title = random.choice(JOB_TITLES_BY_DEPT[dept])
        country = random.choice(COUNTRIES)
        emp_type = random.choices(EMPLOYMENT_TYPES, weights=EMPLOYMENT_TYPE_WEIGHTS, k=1)[0]

        base_email = f"{first.lower()}.{last.lower()}"
        email = f"{base_email}@company.com"
        suffix = 1
        while email in used_emails:
            email = f"{base_email}{suffix}@company.com"
            suffix += 1
        used_emails.add(email)

        hire_date = _random_hire_date()
        yoe = round(random.uniform(0, 20), 1)

        records.append({
            "first_name": first,
            "last_name": last,
            "full_name": f"{first} {last}",
            "email": email,
            "job_title": job_title,
            "department": dept,
            "country": country,
            "salary": _salary_for(country, job_title),
            "currency": CURRENCIES[country],
            "employment_type": emp_type,
            "hire_date": hire_date,
            "years_of_experience": yoe,
            "is_active": True,
        })

    return records


def seed(count: int = 10000) -> None:
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
    )

    if "sqlite" in DATABASE_URL:
        with engine.connect() as conn:
            conn.execute(text("PRAGMA journal_mode=WAL"))
            conn.execute(text("PRAGMA synchronous=NORMAL"))

    Base.metadata.create_all(bind=engine)

    first_names = _load_names("first_names.txt")
    last_names = _load_names("last_names.txt")

    print(f"Loaded {len(first_names)} first names, {len(last_names)} last names.")
    print(f"Possible combinations: {len(first_names) * len(last_names):,}")

    t0 = time.perf_counter()

    with Session(engine) as session:
        existing = session.execute(select(func.count(Employee.id))).scalar_one()
        if existing > 0:
            print(f"Clearing {existing:,} existing employees...")
            session.execute(delete(Employee))
            session.commit()

        print(f"Generating {count:,} employee records...")
        records = generate_employees(first_names, last_names, count)

        print(f"Inserting in batches...")
        BATCH_SIZE = 1000
        for i in range(0, len(records), BATCH_SIZE):
            batch = records[i: i + BATCH_SIZE]
            session.bulk_insert_mappings(Employee, batch)
            session.commit()
            print(f"  Inserted {min(i + BATCH_SIZE, count):,}/{count:,} records")

    elapsed = time.perf_counter() - t0
    print(f"\nDone! Seeded {count:,} employees in {elapsed:.2f}s")
    print(f"Throughput: {count / elapsed:,.0f} records/second")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed the salary management database")
    parser.add_argument("--count", type=int, default=10000, help="Number of employees to seed")
    args = parser.parse_args()

    seed(count=args.count)
