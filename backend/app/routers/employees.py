import math
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas import EmployeeCreate, EmployeeRead, EmployeeUpdate, PaginatedEmployees
from .. import crud

router = APIRouter(prefix="/employees", tags=["employees"])


@router.get("", response_model=PaginatedEmployees)
def list_employees(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None),
    country: Optional[str] = Query(None),
    department: Optional[str] = Query(None),
    employment_type: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    employees, total = crud.get_employees(
        db, page=page, limit=limit,
        search=search, country=country,
        department=department, employment_type=employment_type,
    )
    return PaginatedEmployees(
        items=employees,
        total=total,
        page=page,
        limit=limit,
        pages=math.ceil(total / limit) if total else 0,
    )


@router.post("", response_model=EmployeeRead, status_code=201)
def create_employee(data: EmployeeCreate, db: Session = Depends(get_db)):
    return crud.create_employee(db, data)


@router.get("/countries", response_model=list[str])
def list_countries(db: Session = Depends(get_db)):
    return crud.get_distinct_countries(db)


@router.get("/departments", response_model=list[str])
def list_departments(db: Session = Depends(get_db)):
    return crud.get_distinct_departments(db)


@router.get("/job-titles", response_model=list[str])
def list_job_titles(db: Session = Depends(get_db)):
    return crud.get_distinct_job_titles(db)


@router.get("/{employee_id}", response_model=EmployeeRead)
def get_employee(employee_id: int, db: Session = Depends(get_db)):
    employee = crud.get_employee(db, employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


@router.put("/{employee_id}", response_model=EmployeeRead)
def update_employee(employee_id: int, data: EmployeeUpdate, db: Session = Depends(get_db)):
    employee = crud.update_employee(db, employee_id, data)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


@router.delete("/{employee_id}", status_code=204)
def delete_employee(employee_id: int, db: Session = Depends(get_db)):
    deleted = crud.delete_employee(db, employee_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Employee not found")
