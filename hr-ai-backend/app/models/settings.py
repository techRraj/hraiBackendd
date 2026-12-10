from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base
from app.models.mixins import TimestampMixin


class AppSettings(TimestampMixin, Base):
    __tablename__ = "app_settings"

    id: Mapped[int] = mapped_column(primary_key=True)   # always row 1
    org_name: Mapped[str] = mapped_column(String(200), default="People Ops")
    working_days_per_week: Mapped[int] = mapped_column(Integer, default=5)
    annual_leave_days: Mapped[int] = mapped_column(Integer, default=20)
    sick_leave_days: Mapped[int] = mapped_column(Integer, default=10)
    payroll_currency: Mapped[str] = mapped_column(String(8), default="INR")