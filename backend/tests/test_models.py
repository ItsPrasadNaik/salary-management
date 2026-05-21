"""
RED phase: Tests for Employee model structure.

These tests verify the model has the correct fields and constraints.
Run before implementing models to see them fail, then implement to make them green.
"""
import pytest
from datetime import date
from sqlalchemy import inspect

from app.models import Employee
from app.database import Base


def test_employee_table_name():
    assert Employee.__tablename__ == "employees"


def test_employee_has_required_columns():
    mapper = inspect(Employee)
    column_names = {col.key for col in mapper.columns}

    required = {
        "id", "first_name", "last_name", "full_name",
        "email", "job_title", "department", "country",
        "salary", "currency", "employment_type", "hire_date",
        "is_active", "created_at",
    }
    assert required.issubset(column_names)


def test_employee_email_is_unique():
    mapper = inspect(Employee)
    email_col = mapper.columns["email"]
    assert email_col.unique is True


def test_employee_is_active_defaults_true(db):
    employee = Employee(
        first_name="Bob",
        last_name="Smith",
        full_name="Bob Smith",
        email="bob.smith@test.com",
        job_title="Analyst",
        department="Finance",
        country="United Kingdom",
        salary=55000.0,
        currency="GBP",
        employment_type="Full-time",
        hire_date=date(2021, 6, 1),
    )
    db.add(employee)
    db.commit()
    db.refresh(employee)

    assert employee.is_active is True


def test_employee_full_name_stored_separately(db):
    employee = Employee(
        first_name="Carol",
        last_name="White",
        full_name="Carol White",
        email="carol.white@test.com",
        job_title="Designer",
        department="Design",
        country="Germany",
        salary=70000.0,
        currency="EUR",
        employment_type="Full-time",
        hire_date=date(2020, 1, 15),
    )
    db.add(employee)
    db.commit()
    db.refresh(employee)

    assert employee.full_name == "Carol White"
    assert employee.first_name == "Carol"
    assert employee.last_name == "White"


def test_employee_optional_fields_can_be_none(db):
    employee = Employee(
        first_name="Dan",
        last_name="Lee",
        full_name="Dan Lee",
        email="dan.lee@test.com",
        job_title="Intern",
        department="HR",
        country="India",
        salary=15000.0,
        currency="USD",
        employment_type="Intern",
        hire_date=date(2023, 9, 1),
        years_of_experience=None,
    )
    db.add(employee)
    db.commit()
    db.refresh(employee)

    assert employee.years_of_experience is None
    assert employee.updated_at is None
