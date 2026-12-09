from datetime import date as Date, datetime
from pydantic import BaseModel, EmailStr, Field


# =========================
# SESSION
# =========================

class SessionCreate(BaseModel):
    id: str


class SessionResponse(BaseModel):
    name: str
    lastname: str


# =========================
# USER
# =========================

class UserCreate(BaseModel):
    name: str
    lastname: str
    age: int = Field(gt=0)
    contact: str
    email: EmailStr | None = None


class UserUpdate(BaseModel):
    name: str | None = None
    lastname: str | None = None
    age: int | None = Field(default=None, gt=0)
    contact: str | None = None
    email: EmailStr | None = None


class UserResponse(BaseModel):
    id: str
    name: str
    lastname: str
    age: int
    contact: str
    email: EmailStr | None = None
    profile_picture: str | None = None

    model_config = {"from_attributes": True}


# =========================
# TASK
# =========================

class TaskCreate(BaseModel):
    title: str
    description: str
    frequency: int = Field(ge=1)
    first_date: Date
    date: Date
    notify: bool = False


class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    frequency: int | None = Field(default=None, ge=1)
    first_date: Date | None = None
    date: Date | None = None
    notify: bool | None = None


class TaskResponse(BaseModel):
    id: int
    title: str
    description: str
    frequency: int
    first_date: Date
    date: Date
    notify: bool
    user_id: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
