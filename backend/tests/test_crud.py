"""
RED phase: Tests for CRUD operations.

Write tests first, then implement crud.py to make them pass.
"""
import pytest
from datetime import date

from app import crud
from app.schemas import EmployeeCreate, EmployeeUpdate


def make_employee_data(**overrides) -> EmployeeCreate:
    defaults = {
        "first_name": "Alice",
        "last_name": "Johnson",
        "email": "alice.johnson@test.com",
        "job_title": "Software Engineer",
        "department": "Engineering",
        "country": "United States",
        "salary": 95000.0,
        "currency": "USD",
        "employment_type": "Full-time",
        "hire_date": date(2022, 3, 15),
        "years_of_experience": 5.0,
    }
    defaults.update(overrides)
    return EmployeeCreate(**defaults)


class TestCreateEmployee:
    def test_creates_employee_with_correct_fields(self, db):
        data = make_employee_data()
        employee = crud.create_employee(db, data)

        assert employee.id is not None
        assert employee.first_name == "Alice"
        assert employee.last_name == "Johnson"
        assert employee.full_name == "Alice Johnson"
        assert employee.email == "alice.johnson@test.com"
        assert employee.salary == 95000.0
        assert employee.is_active is True

    def test_full_name_combines_first_and_last(self, db):
        data = make_employee_data(first_name="John", last_name="Doe", email="john.doe@test.com")
        employee = crud.create_employee(db, data)

        assert employee.full_name == "John Doe"

    def test_employee_is_active_by_default(self, db):
        data = make_employee_data()
        employee = crud.create_employee(db, data)

        assert employee.is_active is True

    def test_created_employee_has_id(self, db):
        data = make_employee_data()
        employee = crud.create_employee(db, data)

        assert isinstance(employee.id, int)
        assert employee.id > 0


class TestGetEmployee:
    def test_returns_employee_by_id(self, db):
        data = make_employee_data()
        created = crud.create_employee(db, data)

        found = crud.get_employee(db, created.id)

        assert found is not None
        assert found.id == created.id
        assert found.email == "alice.johnson@test.com"

    def test_returns_none_for_nonexistent_id(self, db):
        result = crud.get_employee(db, 99999)

        assert result is None

    def test_returns_none_for_deleted_employee(self, db):
        data = make_employee_data()
        employee = crud.create_employee(db, data)
        crud.delete_employee(db, employee.id)

        result = crud.get_employee(db, employee.id)

        assert result is None


class TestGetEmployees:
    def test_returns_paginated_list(self, db):
        for i in range(5):
            crud.create_employee(db, make_employee_data(
                email=f"user{i}@test.com",
                first_name=f"User{i}",
            ))

        employees, total = crud.get_employees(db, page=1, limit=3)

        assert len(employees) == 3
        assert total == 5

    def test_second_page_returns_remaining(self, db):
        for i in range(5):
            crud.create_employee(db, make_employee_data(
                email=f"user{i}@test.com",
                first_name=f"User{i}",
            ))

        employees, total = crud.get_employees(db, page=2, limit=3)

        assert len(employees) == 2
        assert total == 5

    def test_search_by_name(self, db):
        crud.create_employee(db, make_employee_data(
            first_name="Zara", last_name="Khan", email="zara@test.com"
        ))
        crud.create_employee(db, make_employee_data(
            first_name="Bob", last_name="Smith", email="bob@test.com"
        ))

        results, total = crud.get_employees(db, search="Zara")

        assert total == 1
        assert results[0].first_name == "Zara"

    def test_filter_by_country(self, db):
        crud.create_employee(db, make_employee_data(
            email="us@test.com", country="United States"
        ))
        crud.create_employee(db, make_employee_data(
            email="uk@test.com", country="United Kingdom"
        ))

        results, total = crud.get_employees(db, country="United Kingdom")

        assert total == 1
        assert results[0].country == "United Kingdom"

    def test_filter_by_department(self, db):
        crud.create_employee(db, make_employee_data(
            email="eng@test.com", department="Engineering"
        ))
        crud.create_employee(db, make_employee_data(
            email="hr@test.com", department="HR"
        ))

        results, total = crud.get_employees(db, department="HR")

        assert total == 1
        assert results[0].department == "HR"

    def test_excludes_inactive_employees(self, db):
        emp = crud.create_employee(db, make_employee_data())
        crud.delete_employee(db, emp.id)

        results, total = crud.get_employees(db)

        assert total == 0
        assert results == []


class TestUpdateEmployee:
    def test_updates_salary(self, db):
        employee = crud.create_employee(db, make_employee_data())
        update = EmployeeUpdate(salary=110000.0)

        updated = crud.update_employee(db, employee.id, update)

        assert updated.salary == 110000.0

    def test_updates_full_name_when_name_changes(self, db):
        employee = crud.create_employee(db, make_employee_data())
        update = EmployeeUpdate(first_name="Alicia")

        updated = crud.update_employee(db, employee.id, update)

        assert updated.first_name == "Alicia"
        assert updated.full_name == "Alicia Johnson"

    def test_returns_none_for_nonexistent_employee(self, db):
        update = EmployeeUpdate(salary=50000.0)

        result = crud.update_employee(db, 99999, update)

        assert result is None

    def test_partial_update_preserves_other_fields(self, db):
        employee = crud.create_employee(db, make_employee_data())
        original_email = employee.email
        update = EmployeeUpdate(job_title="Senior Engineer")

        updated = crud.update_employee(db, employee.id, update)

        assert updated.job_title == "Senior Engineer"
        assert updated.email == original_email


class TestDeleteEmployee:
    def test_soft_deletes_employee(self, db):
        employee = crud.create_employee(db, make_employee_data())

        result = crud.delete_employee(db, employee.id)

        assert result is True
        assert crud.get_employee(db, employee.id) is None

    def test_returns_false_for_nonexistent_employee(self, db):
        result = crud.delete_employee(db, 99999)

        assert result is False


class TestDistinctLists:
    def test_get_distinct_countries(self, db):
        crud.create_employee(db, make_employee_data(email="us@test.com", country="United States"))
        crud.create_employee(db, make_employee_data(email="uk@test.com", country="United Kingdom"))
        crud.create_employee(db, make_employee_data(email="us2@test.com", country="United States"))

        countries = crud.get_distinct_countries(db)

        assert sorted(countries) == ["United Kingdom", "United States"]

    def test_get_distinct_departments(self, db):
        crud.create_employee(db, make_employee_data(email="eng@test.com", department="Engineering"))
        crud.create_employee(db, make_employee_data(email="hr@test.com", department="HR"))

        departments = crud.get_distinct_departments(db)

        assert "Engineering" in departments
        assert "HR" in departments
