from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict
from app.models.user import Role


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    role: Role | None = None  # ✅ Allow NULL roles temporarily to stop the 500 crash
    full_name: str | None = None
    is_active: bool
    created_at: datetime