from fastapi import APIRouter
from app.api.v1 import (
    ai, attendance, auth, departments, employees, leave, payroll, recruitment,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(employees.router)
api_router.include_router(departments.router)
api_router.include_router(attendance.router)
api_router.include_router(leave.router)
api_router.include_router(payroll.router)
api_router.include_router(recruitment.router)
api_router.include_router(ai.router)