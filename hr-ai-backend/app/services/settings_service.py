from sqlalchemy.orm import Session
from app.models.settings import AppSettings


DEFAULTS = {
    "org_name": "People Ops",
    "working_days_per_week": 5,
    "annual_leave_days": 20,
    "sick_leave_days": 10,
    "payroll_currency": "INR",
}


def get_settings_row(db: Session) -> AppSettings:
    row = db.get(AppSettings, 1)
    if not row:
        row = AppSettings(id=1, **DEFAULTS)
        db.add(row)
        db.commit()
        db.refresh(row)
    return row


def update_settings(db: Session, data: dict) -> AppSettings:
    row = get_settings_row(db)
    for k, v in data.items():
        if v is not None and hasattr(row, k):
            setattr(row, k, v)
    db.commit()
    db.refresh(row)
    return row


def entitlements(db: Session) -> dict[str, int]:
    row = get_settings_row(db)
    return {
        "annual": row.annual_leave_days,
        "sick": row.sick_leave_days,
    }