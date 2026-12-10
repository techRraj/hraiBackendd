from datetime import date
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.employee import Employee
from app.models.leave_balance import LeaveBalance


def _days_inclusive(start: date, end: date) -> int:
    return (end - start).days + 1


def get_or_create(
    db: Session, employee_id: int, year: int, leave_type: str
) -> LeaveBalance | None:
    """Return the balance row, creating it with default entitlement from settings on first use.
    Returns None for unlimited leave types (unpaid)."""
    
    # Normalize leave type if needed, ensuring we only track specific types
    if leave_type not in ("annual", "sick", "unpaid"):
        leave_type = "annual"
        
    if leave_type == "unpaid":
        return None

    row = db.scalar(
        select(LeaveBalance).where(
            LeaveBalance.employee_id == employee_id,
            LeaveBalance.year == year,
            LeaveBalance.leave_type == leave_type,
        )
    )
    if row:
        return row

    # Fetch entitlements from settings service instead of hardcoded constant
    from app.services import settings_service
    ents = settings_service.entitlements(db)

    row = LeaveBalance(
        employee_id=employee_id,
        year=year,
        leave_type=leave_type,
        entitled=ents.get(leave_type, 0),
        used=0,
    )
    db.add(row)
    db.flush()
    return row


def remaining(db: Session, employee_id: int, year: int, leave_type: str) -> int | None:
    row = get_or_create(db, employee_id, year, leave_type)
    if row is None:
        return None  # unlimited
    return max(row.entitled - row.used, 0)


def check_and_reserve(
    db: Session, employee_id: int, leave_type: str, start: date, end: date
) -> None:
    """Raise ValueError if the employee lacks balance. Does NOT increment yet
    (reservation happens on approval)."""
    row = get_or_create(db, employee_id, start.year, leave_type)
    if row is None:
        return
    requested = _days_inclusive(start, end)
    available = max(row.entitled - row.used, 0)
    if requested > available:
        raise ValueError(
            f"Insufficient {leave_type} balance: requested {requested}, available {available}"
        )


def apply_usage(
    db: Session, employee_id: int, leave_type: str, start: date, end: date
) -> None:
    """Increment used days. Called when leave is approved."""
    row = get_or_create(db, employee_id, start.year, leave_type)
    if row is None:
        return
    row.used += _days_inclusive(start, end)
    db.flush()


def refund_usage(
    db: Session, employee_id: int, leave_type: str, start: date, end: date
) -> None:
    """Decrement used days. Called when an approved leave is cancelled."""
    row = get_or_create(db, employee_id, start.year, leave_type)
    if row is None:
        return
    row.used = max(row.used - _days_inclusive(start, end), 0)
    db.flush()


def list_for_employee(db: Session, employee_id: int, year: int) -> list[LeaveBalance]:
    rows = db.scalars(
        select(LeaveBalance).where(
            LeaveBalance.employee_id == employee_id,
            LeaveBalance.year == year,
        )
    ).all()
    # Ensure the two tracked types always exist in the response
    existing = {r.leave_type for r in rows}
    for t in ("annual", "sick"):
        if t not in existing:
            rows.append(get_or_create(db, employee_id, year, t))
    db.commit()
    return rows