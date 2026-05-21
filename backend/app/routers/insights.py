from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas import (
    CountryStats, JobTitleStats, DepartmentStats,
    OverviewStats, SalaryBand, TopEarner,
)
from .. import crud

router = APIRouter(prefix="/insights", tags=["insights"])


@router.get("/overview", response_model=OverviewStats)
def overview(db: Session = Depends(get_db)):
    return crud.get_overview_stats(db)


@router.get("/by-country", response_model=List[CountryStats])
def by_country(db: Session = Depends(get_db)):
    return crud.get_country_stats(db)


@router.get("/by-country/{country}", response_model=List[JobTitleStats])
def by_country_detail(country: str, db: Session = Depends(get_db)):
    return crud.get_job_title_stats_by_country(db, country)


@router.get("/by-department", response_model=List[DepartmentStats])
def by_department(db: Session = Depends(get_db)):
    return crud.get_department_stats(db)


@router.get("/top-earners", response_model=List[TopEarner])
def top_earners(limit: int = Query(10, ge=1, le=50), db: Session = Depends(get_db)):
    return crud.get_top_earners(db, limit=limit)


@router.get("/salary-distribution", response_model=List[SalaryBand])
def salary_distribution(db: Session = Depends(get_db)):
    return crud.get_salary_distribution(db)


@router.get("/by-employment-type")
def by_employment_type(db: Session = Depends(get_db)):
    return crud.get_employment_type_stats(db)
