# backend/app/api/v1/router.py
from fastapi import APIRouter
from app.api.v1 import (
    ai, attendance, auth, departments, employees, leave, payroll, 
    recruitment, reports, screening, users, audit, settings, me, chat
)

api_router = APIRouter()

# ✅ All prefixes defined HERE only
api_router.include_router(auth.router, prefix="/auth")
api_router.include_router(users.router, prefix="/users")
api_router.include_router(employees.router, prefix="/employees")
api_router.include_router(departments.router, prefix="/departments")
api_router.include_router(attendance.router, prefix="/attendance")
api_router.include_router(leave.router, prefix="/leave")
api_router.include_router(payroll.router, prefix="/payroll")
api_router.include_router(recruitment.router, prefix="/recruitment")
api_router.include_router(screening.router, prefix="/screening")
api_router.include_router(reports.router, prefix="/reports")
api_router.include_router(me.router, prefix="/me")
api_router.include_router(audit.router, prefix="/audit")
api_router.include_router(settings.router, prefix="/settings")

# ✅ Both AI endpoints registered here
api_router.include_router(ai.router, prefix="/ai")      # Handles /api/v1/ai/ask
api_router.include_router(chat.router, prefix="/chat")   # Handles /api/v1/chat/ask