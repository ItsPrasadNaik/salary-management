"""
RED phase: Tests for salary insight calculations.

These verify the analytics logic before the insights router is built.
"""
import pytest
from datetime import date

from app import crud
from app.schemas import EmployeeCreate


def make_employee(email, country, job_title, department, salary, employment_type="Full-time") -> EmployeeCreate:
    return EmployeeCreate(
        first_name="Test",
        last_name="User",
        email=email,
        job_title=job_title,
        department=department,
        country=country,
        salary=salary,
        currency="USD",
        employment_type=employment_type,
        hire_date=date(2020, 1, 1),
    )


class TestOverviewStats:
    def test_returns_zeros_on_empty_db(self, db):
        stats = crud.get_overview_stats(db)

        assert stats["total_employees"] == 0
        assert stats["avg_salary"] == 0
        assert stats["total_countries"] == 0

    def test_correct_totals_with_data(self, db):
        crud.create_employee(db, make_employee("a@t.com", "US", "Engineer", "Eng", 100000))
        crud.create_employee(db, make_employee("b@t.com", "UK", "Analyst", "Finance", 60000))

        stats = crud.get_overview_stats(db)

        assert stats["total_employees"] == 2
        assert stats["avg_salary"] == 80000.0
        assert stats["min_salary"] == 60000.0
        assert stats["max_salary"] == 100000.0
        assert stats["total_countries"] == 2

    def test_excludes_inactive_employees(self, db):
        emp = crud.create_employee(db, make_employee("x@t.com", "US", "Engineer", "Eng", 200000))
        crud.delete_employee(db, emp.id)

        stats = crud.get_overview_stats(db)

        assert stats["total_employees"] == 0


class TestCountryStats:
    def test_groups_by_country(self, db):
        crud.create_employee(db, make_employee("a@t.com", "United States", "Dev", "Eng", 90000))
        crud.create_employee(db, make_employee("b@t.com", "United States", "Dev", "Eng", 110000))
        crud.create_employee(db, make_employee("c@t.com", "Germany", "Dev", "Eng", 70000))

        stats = crud.get_country_stats(db)

        assert len(stats) == 2
        us_stats = next(s for s in stats if s["country"] == "United States")
        assert us_stats["headcount"] == 2
        assert us_stats["min_salary"] == 90000.0
        assert us_stats["max_salary"] == 110000.0
        assert us_stats["avg_salary"] == 100000.0

    def test_returns_empty_list_on_empty_db(self, db):
        stats = crud.get_country_stats(db)

        assert stats == []


class TestJobTitleStatsByCountry:
    def test_filters_by_country(self, db):
        crud.create_employee(db, make_employee("a@t.com", "United States", "Engineer", "Eng", 100000))
        crud.create_employee(db, make_employee("b@t.com", "United States", "Manager", "Eng", 130000))
        crud.create_employee(db, make_employee("c@t.com", "India", "Engineer", "Eng", 30000))

        stats = crud.get_job_title_stats_by_country(db, "United States")

        assert len(stats) == 2
        assert all(s["country"] == "United States" for s in stats)

    def test_avg_salary_per_job_title(self, db):
        crud.create_employee(db, make_employee("a@t.com", "United States", "Engineer", "Eng", 80000))
        crud.create_employee(db, make_employee("b@t.com", "United States", "Engineer", "Eng", 100000))

        stats = crud.get_job_title_stats_by_country(db, "United States")

        engineer_stat = next(s for s in stats if s["job_title"] == "Engineer")
        assert engineer_stat["avg_salary"] == 90000.0
        assert engineer_stat["headcount"] == 2

    def test_returns_empty_for_unknown_country(self, db):
        stats = crud.get_job_title_stats_by_country(db, "Narnia")

        assert stats == []


class TestDepartmentStats:
    def test_groups_by_department(self, db):
        crud.create_employee(db, make_employee("a@t.com", "US", "Dev", "Engineering", 100000))
        crud.create_employee(db, make_employee("b@t.com", "US", "PM", "Product", 120000))
        crud.create_employee(db, make_employee("c@t.com", "US", "HR", "HR", 70000))

        stats = crud.get_department_stats(db)

        assert len(stats) == 3
        eng_stat = next(s for s in stats if s["department"] == "Engineering")
        assert eng_stat["headcount"] == 1
        assert eng_stat["avg_salary"] == 100000.0


class TestTopEarners:
    def test_returns_top_n_earners(self, db):
        salaries = [50000, 120000, 95000, 200000, 80000]
        for i, salary in enumerate(salaries):
            crud.create_employee(db, make_employee(f"u{i}@t.com", "US", "Dev", "Eng", salary))

        top = crud.get_top_earners(db, limit=3)

        assert len(top) == 3
        assert top[0].salary == 200000
        assert top[1].salary == 120000
        assert top[2].salary == 95000

    def test_excludes_inactive(self, db):
        emp = crud.create_employee(db, make_employee("a@t.com", "US", "Dev", "Eng", 999999))
        crud.delete_employee(db, emp.id)
        crud.create_employee(db, make_employee("b@t.com", "US", "Dev", "Eng", 80000))

        top = crud.get_top_earners(db, limit=5)

        assert len(top) == 1
        assert top[0].salary == 80000


class TestSalaryDistribution:
    def test_correct_band_assignment(self, db):
        salaries_by_band = {
            "< $30k": 20000,
            "$30k–$60k": 45000,
            "$60k–$100k": 80000,
            "$100k–$150k": 125000,
            "$150k–$200k": 175000,
            "> $200k": 250000,
        }
        for i, salary in enumerate(salaries_by_band.values()):
            crud.create_employee(db, make_employee(f"u{i}@t.com", "US", "Dev", "Eng", salary))

        distribution = crud.get_salary_distribution(db)

        for band in distribution:
            assert band["count"] == 1

    def test_returns_all_bands_even_if_empty(self, db):
        distribution = crud.get_salary_distribution(db)

        assert len(distribution) == 6
        assert all(band["count"] == 0 for band in distribution)
