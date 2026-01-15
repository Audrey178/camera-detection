import uuid
from typing import Optional
from datetime import datetime
from sqlmodel import Field, SQLModel

class User(SQLModel, table=True):
    __tablename__ = "users"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    username: str = Field(max_length=50)
    gmail: str = Field(max_length=100, unique=True)
    password: str = Field(max_length=255)
    role: str = Field(default="user", max_length=20)
    fcm_token: Optional[str] = Field(default=None, max_length=255)
    is_active: bool = Field(default=True)
    password_reset_token: Optional[str] = None
    password_reset_expires: Optional[datetime] = None
    password_changed_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)