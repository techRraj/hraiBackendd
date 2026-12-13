# backend/app/models/payroll.py
from sqlalchemy import Column, Integer, Float, String, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import relationship
from app.core.database import Base  # ✅ Fixes "Base" undefined error
import enum

# ✅ Define the missing PayrollStatus Enum
class PayrollStatus(str, enum.Enum):
    pending = "pending"
    paid = "paid"
    cancelled = "cancelled"

class Payroll(Base):
    __tablename__ = "payrolls"
    
    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    year = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False)
    
    base_salary = Column(Float, default=0.0)
    bonus = Column(Float, default=0.0)
    deductions = Column(Float, default=0.0)
    net_salary = Column(Float, default=0.0)
    
    # ✅ Use the Enum for status
    status = Column(SAEnum(PayrollStatus), default=PayrollStatus.pending, nullable=False)
    
    # Relationship (optional, but good practice)
    employee = relationship("Employee", back_populates="payrolls")