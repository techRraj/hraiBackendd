from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.models.leave import LeaveRequest, LeaveStatus
from app.schemas.leave import LeaveCreate, LeaveDecision


def create(db: Session, data: LeaveCreate, employee_id: int) -> LeaveRequest:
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
    row.status = data.status
    row.decision_note = data.decision_note
    row.decided_by_id = decider_id
    db.commit()
    db.refresh(row)
    return row