from datetime import datetime, date
from sqlalchemy import (
    Column, Integer, String, Float, Date, DateTime, Boolean, Index
)
from sqlalchemy.sql import func
from .database import Base


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    full_name = Column(String(200), nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    job_title = Column(String(150), nullable=False, index=True)
    department = Column(String(100), nullable=False, index=True)
    country = Column(String(100), nullable=False, index=True)
    salary = Column(Float, nullable=False)
    currency = Column(String(10), nullable=False, default="USD")
    employment_type = Column(String(50), nullable=False, default="Full-time")
    hire_date = Column(Date, nullable=False)
    years_of_experience = Column(Float, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

    __table_args__ = (
        Index("idx_country_job_title", "country", "job_title"),
        Index("idx_country_department", "country", "department"),
        Index("idx_active_country", "is_active", "country"),
    )
