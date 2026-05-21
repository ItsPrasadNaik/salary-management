import math
from typing import Optional, List, Tuple
from sqlalchemy import select, func, desc, or_
from sqlalchemy.orm import Session

from .models import Employee
from .schemas import EmployeeCreate, EmployeeUpdate


# ---------------------------------------------------------------------------
# Employee CRUD
# ---------------------------------------------------------------------------

def create_employee(db: Session, data: EmployeeCreate) -> Employee:
    employee = Employee(
        first_name=data.first_name,
        last_name=data.last_name,
        full_name=f"{data.first_name} {data.last_name}",
        email=data.email,
        job_title=data.job_title,
        department=data.department,
        country=data.country,
        salary=data.salary,
        currency=data.currency,
        employment_type=data.employment_type,
        hire_date=data.hire_date,
        years_of_experience=data.years_of_experience,
    )
    db.add(employee)
    db.commit()
    db.refresh(employee)
    return employee


def get_employee(db: Session, employee_id: int) -> Optional[Employee]:
    return db.execute(
        select(Employee).where(Employee.id == employee_id, Employee.is_active == True)
    ).scalar_one_or_none()


def get_employees(
    db: Session,
    page: int = 1,
    limit: int = 20,
    search: Optional[str] = None,
    country: Optional[str] = None,
    department: Optional[str] = None,
    employment_type: Optional[str] = None,
) -> Tuple[List[Employee], int]:
    query = select(Employee).where(Employee.is_active == True)

    if search:
        term = f"%{search}%"
        query = query.where(
            or_(
                Employee.full_name.ilike(term),
                Employee.email.ilike(term),
                Employee.job_title.ilike(term),
            )
        )
    if country:
        query = query.where(Employee.country == country)
    if department:
        query = query.where(Employee.department == department)
    if employment_type:
        query = query.where(Employee.employment_type == employment_type)

    total = db.execute(select(func.count()).select_from(query.subquery())).scalar_one()
    employees = db.execute(
        query.order_by(Employee.full_name).offset((page - 1) * limit).limit(limit)
    ).scalars().all()

    return list(employees), total


def update_employee(db: Session, employee_id: int, data: EmployeeUpdate) -> Optional[Employee]:
    employee = get_employee(db, employee_id)
    if not employee:
        return None

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(employee, field, value)

    if "first_name" in update_data or "last_name" in update_data:
        employee.full_name = f"{employee.first_name} {employee.last_name}"

    db.commit()
    db.refresh(employee)
    return employee


def delete_employee(db: Session, employee_id: int) -> bool:
    employee = get_employee(db, employee_id)
    if not employee:
        return False
    employee.is_active = False
    db.commit()
    return True


def get_distinct_countries(db: Session) -> List[str]:
    rows = db.execute(
        select(Employee.country)
        .where(Employee.is_active == True)
        .distinct()
        .order_by(Employee.country)
    ).scalars().all()
    return list(rows)


def get_distinct_departments(db: Session) -> List[str]:
    rows = db.execute(
        select(Employee.department)
        .where(Employee.is_active == True)
        .distinct()
        .order_by(Employee.department)
    ).scalars().all()
    return list(rows)


def get_distinct_job_titles(db: Session) -> List[str]:
    rows = db.execute(
        select(Employee.job_title)
        .where(Employee.is_active == True)
        .distinct()
        .order_by(Employee.job_title)
    ).scalars().all()
    return list(rows)


# ---------------------------------------------------------------------------
# Insights
# ---------------------------------------------------------------------------

def get_overview_stats(db: Session) -> dict:
    result = db.execute(
        select(
            func.count(Employee.id).label("total_employees"),
            func.avg(Employee.salary).label("avg_salary"),
            func.min(Employee.salary).label("min_salary"),
            func.max(Employee.salary).label("max_salary"),
        ).where(Employee.is_active == True)
    ).one()

    total_countries = db.execute(
        select(func.count(func.distinct(Employee.country))).where(Employee.is_active == True)
    ).scalar_one()

    total_departments = db.execute(
        select(func.count(func.distinct(Employee.department))).where(Employee.is_active == True)
    ).scalar_one()

    return {
        "total_employees": result.total_employees or 0,
        "avg_salary": round(result.avg_salary or 0, 2),
        "min_salary": result.min_salary or 0,
        "max_salary": result.max_salary or 0,
        "total_countries": total_countries,
        "total_departments": total_departments,
    }


def get_country_stats(db: Session) -> List[dict]:
    rows = db.execute(
        select(
            Employee.country,
            func.count(Employee.id).label("headcount"),
            func.min(Employee.salary).label("min_salary"),
            func.max(Employee.salary).label("max_salary"),
            func.avg(Employee.salary).label("avg_salary"),
        )
        .where(Employee.is_active == True)
        .group_by(Employee.country)
        .order_by(Employee.country)
    ).all()

    return [
        {
            "country": r.country,
            "headcount": r.headcount,
            "min_salary": round(r.min_salary, 2),
            "max_salary": round(r.max_salary, 2),
            "avg_salary": round(r.avg_salary, 2),
        }
        for r in rows
    ]


def get_job_title_stats_by_country(db: Session, country: str) -> List[dict]:
    rows = db.execute(
        select(
            Employee.job_title,
            func.count(Employee.id).label("headcount"),
            func.avg(Employee.salary).label("avg_salary"),
            func.min(Employee.salary).label("min_salary"),
            func.max(Employee.salary).label("max_salary"),
        )
        .where(Employee.is_active == True, Employee.country == country)
        .group_by(Employee.job_title)
        .order_by(desc(func.avg(Employee.salary)))
    ).all()

    return [
        {
            "job_title": r.job_title,
            "country": country,
            "headcount": r.headcount,
            "avg_salary": round(r.avg_salary, 2),
            "min_salary": round(r.min_salary, 2),
            "max_salary": round(r.max_salary, 2),
        }
        for r in rows
    ]


def get_department_stats(db: Session) -> List[dict]:
    rows = db.execute(
        select(
            Employee.department,
            func.count(Employee.id).label("headcount"),
            func.avg(Employee.salary).label("avg_salary"),
            func.min(Employee.salary).label("min_salary"),
            func.max(Employee.salary).label("max_salary"),
        )
        .where(Employee.is_active == True)
        .group_by(Employee.department)
        .order_by(desc(func.count(Employee.id)))
    ).all()

    return [
        {
            "department": r.department,
            "headcount": r.headcount,
            "avg_salary": round(r.avg_salary, 2),
            "min_salary": round(r.min_salary, 2),
            "max_salary": round(r.max_salary, 2),
        }
        for r in rows
    ]


def get_top_earners(db: Session, limit: int = 10) -> List[Employee]:
    return db.execute(
        select(Employee)
        .where(Employee.is_active == True)
        .order_by(desc(Employee.salary))
        .limit(limit)
    ).scalars().all()


def get_salary_distribution(db: Session) -> List[dict]:
    salaries = db.execute(
        select(Employee.salary).where(Employee.is_active == True)
    ).scalars().all()

    bands = [
        {"range": "< $30k", "min": 0, "max": 30_000, "count": 0},
        {"range": "$30k–$60k", "min": 30_000, "max": 60_000, "count": 0},
        {"range": "$60k–$100k", "min": 60_000, "max": 100_000, "count": 0},
        {"range": "$100k–$150k", "min": 100_000, "max": 150_000, "count": 0},
        {"range": "$150k–$200k", "min": 150_000, "max": 200_000, "count": 0},
        {"range": "> $200k", "min": 200_000, "max": math.inf, "count": 0},
    ]

    for salary in salaries:
        for band in bands:
            if band["min"] <= salary < band["max"]:
                band["count"] += 1
                break

    return [{"range": b["range"], "count": b["count"]} for b in bands]


def get_employment_type_stats(db: Session) -> List[dict]:
    rows = db.execute(
        select(
            Employee.employment_type,
            func.count(Employee.id).label("headcount"),
            func.avg(Employee.salary).label("avg_salary"),
        )
        .where(Employee.is_active == True)
        .group_by(Employee.employment_type)
        .order_by(desc(func.count(Employee.id)))
    ).all()

    return [
        {
            "employment_type": r.employment_type,
            "headcount": r.headcount,
            "avg_salary": round(r.avg_salary, 2),
        }
        for r in rows
    ]
