from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict
from app.models.user import Role


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    full_name: str
    role: Role
    is_active: bool
    created_at: datetime