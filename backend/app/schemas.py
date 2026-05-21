from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, field_validator


EMPLOYMENT_TYPES = ["Full-time", "Part-time", "Contract", "Intern"]


class EmployeeBase(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    email: str = Field(..., min_length=5, max_length=255)
    job_title: str = Field(..., min_length=1, max_length=150)
    department: str = Field(..., min_length=1, max_length=100)
    country: str = Field(..., min_length=1, max_length=100)
    salary: float = Field(..., gt=0)
    currency: str = Field(default="USD", max_length=10)
    employment_type: str = Field(default="Full-time")
    hire_date: date
    years_of_experience: Optional[float] = Field(default=None, ge=0)

    @field_validator("employment_type")
    @classmethod
    def validate_employment_type(cls, v: str) -> str:
        if v not in EMPLOYMENT_TYPES:
            raise ValueError(f"employment_type must be one of {EMPLOYMENT_TYPES}")
        return v

    @field_validator("salary")
    @classmethod
    def validate_salary(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("salary must be positive")
        return v


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(BaseModel):
    first_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    email: Optional[str] = Field(default=None, min_length=5, max_length=255)
    job_title: Optional[str] = Field(default=None, min_length=1, max_length=150)
    department: Optional[str] = Field(default=None, min_length=1, max_length=100)
    country: Optional[str] = Field(default=None, min_length=1, max_length=100)
    salary: Optional[float] = Field(default=None, gt=0)
    currency: Optional[str] = Field(default=None, max_length=10)
    employment_type: Optional[str] = None
    hire_date: Optional[date] = None
    years_of_experience: Optional[float] = Field(default=None, ge=0)

    @field_validator("employment_type")
    @classmethod
    def validate_employment_type(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in EMPLOYMENT_TYPES:
            raise ValueError(f"employment_type must be one of {EMPLOYMENT_TYPES}")
        return v


class EmployeeRead(EmployeeBase):
    id: int
    full_name: str
    is_active: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class PaginatedEmployees(BaseModel):
    items: List[EmployeeRead]
    total: int
    page: int
    limit: int
    pages: int


# Insight schemas

class CountryStats(BaseModel):
    country: str
    headcount: int
    min_salary: float
    max_salary: float
    avg_salary: float


class JobTitleStats(BaseModel):
    job_title: str
    country: str
    headcount: int
    avg_salary: float
    min_salary: float
    max_salary: float


class DepartmentStats(BaseModel):
    department: str
    headcount: int
    avg_salary: float
    min_salary: float
    max_salary: float


class OverviewStats(BaseModel):
    total_employees: int
    avg_salary: float
    min_salary: float
    max_salary: float
    total_countries: int
    total_departments: int


class SalaryBand(BaseModel):
    range: str
    count: int


class TopEarner(BaseModel):
    id: int
    full_name: str
    job_title: str
    department: str
    country: str
    salary: float
    currency: str

    model_config = {"from_attributes": True}
