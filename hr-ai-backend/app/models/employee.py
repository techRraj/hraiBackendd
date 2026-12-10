from datetime import date
from sqlalchemy import String, Date, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.mixins import TimestampMixin


class Employee(TimestampMixin, Base):
    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True, nullable=False)
    employee_code: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)
    first_name: Mapped[str] = mapped_column(String(120), nullable=False)
    last_name: Mapped[str] = mapped_column(String(120), nullable=False)
    job_title: Mapped[str] = mapped_column(String(120), nullable=False)
    department_id: Mapped[int | None] = mapped_column(ForeignKey("departments.id"))
    hire_date: Mapped[date] = mapped_column(Date, nullable=False)
    salary: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    phone: Mapped[str | None] = mapped_column(String(32))

    user: Mapped["User"] = relationship(back_populates="employee")
    department: Mapped["Department"] = relationship(
        back_populates="employees", foreign_keys=[department_id]
    )
    attendance: Mapped[list["Attendance"]] = relationship(back_populates="employee")
    leave_requests: Mapped[list["LeaveRequest"]] = relationship(back_populates="employee")
    payrolls: Mapped[list["Payroll"]] = relationship(back_populates="employee")
    leave_balances: Mapped[list["LeaveBalance"]] = relationship(back_populates="employee")