"""
RED phase: API integration tests.

These verify the HTTP layer behavior — status codes, response shapes, error handling.
"""
import pytest


class TestHealthEndpoint:
    def test_health_returns_ok(self, client):
        response = client.get("/health")

        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


class TestCreateEmployee:
    def test_create_returns_201(self, client, sample_employee_data):
        response = client.post("/api/v1/employees", json=sample_employee_data)

        assert response.status_code == 201

    def test_create_returns_employee_with_id(self, client, sample_employee_data):
        response = client.post("/api/v1/employees", json=sample_employee_data)
        body = response.json()

        assert "id" in body
        assert body["full_name"] == "Alice Johnson"
        assert body["email"] == "alice.johnson@company.com"

    def test_create_with_missing_required_field_returns_422(self, client):
        incomplete = {"first_name": "Alice", "last_name": "Johnson"}

        response = client.post("/api/v1/employees", json=incomplete)

        assert response.status_code == 422

    def test_create_with_negative_salary_returns_422(self, client, sample_employee_data):
        sample_employee_data["salary"] = -5000

        response = client.post("/api/v1/employees", json=sample_employee_data)

        assert response.status_code == 422

    def test_create_with_invalid_employment_type_returns_422(self, client, sample_employee_data):
        sample_employee_data["employment_type"] = "Freelancer"

        response = client.post("/api/v1/employees", json=sample_employee_data)

        assert response.status_code == 422


class TestListEmployees:
    def test_empty_db_returns_empty_list(self, client):
        response = client.get("/api/v1/employees")
        body = response.json()

        assert response.status_code == 200
        assert body["items"] == []
        assert body["total"] == 0

    def test_pagination_fields_present(self, client, sample_employee_data):
        client.post("/api/v1/employees", json=sample_employee_data)
        response = client.get("/api/v1/employees?page=1&limit=10")
        body = response.json()

        assert "total" in body
        assert "page" in body
        assert "limit" in body
        assert "pages" in body

    def test_search_filters_results(self, client, sample_employee_data):
        client.post("/api/v1/employees", json=sample_employee_data)
        second = {**sample_employee_data, "email": "bob@test.com", "first_name": "Bob", "last_name": "Smith"}
        client.post("/api/v1/employees", json=second)

        response = client.get("/api/v1/employees?search=Alice")
        body = response.json()

        assert body["total"] == 1
        assert body["items"][0]["first_name"] == "Alice"


class TestGetEmployee:
    def test_get_by_id_returns_employee(self, client, sample_employee_data):
        created = client.post("/api/v1/employees", json=sample_employee_data).json()
        response = client.get(f"/api/v1/employees/{created['id']}")

        assert response.status_code == 200
        assert response.json()["id"] == created["id"]

    def test_get_nonexistent_returns_404(self, client):
        response = client.get("/api/v1/employees/99999")

        assert response.status_code == 404


class TestUpdateEmployee:
    def test_update_salary(self, client, sample_employee_data):
        created = client.post("/api/v1/employees", json=sample_employee_data).json()
        response = client.put(
            f"/api/v1/employees/{created['id']}",
            json={"salary": 120000.0},
        )

        assert response.status_code == 200
        assert response.json()["salary"] == 120000.0

    def test_update_nonexistent_returns_404(self, client):
        response = client.put("/api/v1/employees/99999", json={"salary": 50000.0})

        assert response.status_code == 404


class TestDeleteEmployee:
    def test_delete_returns_204(self, client, sample_employee_data):
        created = client.post("/api/v1/employees", json=sample_employee_data).json()
        response = client.delete(f"/api/v1/employees/{created['id']}")

        assert response.status_code == 204

    def test_deleted_employee_not_found(self, client, sample_employee_data):
        created = client.post("/api/v1/employees", json=sample_employee_data).json()
        client.delete(f"/api/v1/employees/{created['id']}")

        response = client.get(f"/api/v1/employees/{created['id']}")

        assert response.status_code == 404

    def test_delete_nonexistent_returns_404(self, client):
        response = client.delete("/api/v1/employees/99999")

        assert response.status_code == 404


class TestInsightsEndpoints:
    def test_overview_empty_db(self, client):
        response = client.get("/api/v1/insights/overview")
        body = response.json()

        assert response.status_code == 200
        assert body["total_employees"] == 0

    def test_by_country_returns_list(self, client, sample_employee_data):
        client.post("/api/v1/employees", json=sample_employee_data)
        response = client.get("/api/v1/insights/by-country")
        body = response.json()

        assert response.status_code == 200
        assert isinstance(body, list)
        assert len(body) == 1
        assert body[0]["country"] == "United States"

    def test_by_country_detail(self, client, sample_employee_data):
        client.post("/api/v1/employees", json=sample_employee_data)
        response = client.get("/api/v1/insights/by-country/United States")

        assert response.status_code == 200
        body = response.json()
        assert isinstance(body, list)
        assert body[0]["job_title"] == "Software Engineer"

    def test_top_earners_returns_sorted_list(self, client, sample_employee_data):
        client.post("/api/v1/employees", json=sample_employee_data)
        second = {**sample_employee_data, "email": "top@test.com", "salary": 200000}
        client.post("/api/v1/employees", json=second)

        response = client.get("/api/v1/insights/top-earners?limit=2")
        body = response.json()

        assert body[0]["salary"] > body[1]["salary"]

    def test_salary_distribution_has_six_bands(self, client):
        response = client.get("/api/v1/insights/salary-distribution")
        body = response.json()

        assert response.status_code == 200
        assert len(body) == 6
