from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.models.employee import Employee
from app.models.leave import LeaveRequest, LeaveStatus
from app.schemas.leave import LeaveCreate, LeaveDecision
from app.services import leave_balance_service


def create(db: Session, data: LeaveCreate, employee_id: int) -> LeaveRequest:
    leave_balance_service.check_and_reserve(
        db, employee_id, data.leave_type, data.start_date, data.end_date
    )
    row = LeaveRequest(employee_id=employee_id, **data.model_dump(exclude={"employee_id"}))
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def list_all(db: Session, status: LeaveStatus | None = None, page: int = 1, size: int = 20):
    stmt = select(LeaveRequest)
    if status:
        stmt = stmt.where(LeaveRequest.status == status)
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows = db.scalars(
        stmt.order_by(LeaveRequest.created_at.desc()).offset((page - 1) * size).limit(size)
    ).all()
    return rows, total


def decide(db: Session, leave_id: int, data: LeaveDecision, decider_id: int) -> LeaveRequest:
    row = db.get(LeaveRequest, leave_id)
    if not row:
        raise ValueError("Leave request not found")
    if row.status != LeaveStatus.pending:
        raise ValueError("Only pending requests can be decided")

    if data.status == LeaveStatus.approved:
        # Re-check in case other requests drained the balance between submit and approval
        leave_balance_service.check_and_reserve(
            db, row.employee_id, row.leave_type, row.start_date, row.end_date
        )
        leave_balance_service.apply_usage(
            db, row.employee_id, row.leave_type, row.start_date, row.end_date
        )

    row.status = data.status
    row.decision_note = data.decision_note
    row.decided_by_id = decider_id
    db.commit()
    db.refresh(row)
    return row


def cancel(db: Session, leave_id: int, actor_id: int) -> LeaveRequest:
    row = db.get(LeaveRequest, leave_id)
    if not row:
        raise ValueError("Leave request not found")
    if row.status == LeaveStatus.cancelled:
        return row
    if row.status == LeaveStatus.approved:
        leave_balance_service.refund_usage(
            db, row.employee_id, row.leave_type, row.start_date, row.end_date
        )
    row.status = LeaveStatus.cancelled
    row.decided_by_id = actor_id
    db.commit()
    db.refresh(row)
    return row