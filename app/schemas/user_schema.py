from pydantic import BaseModel, EmailStr
from enum import Enum

# Define roles
class UserRole(str, Enum):
    PASSENGER = "passenger"
    ADMIN = "admin"

# Schema for user registration
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: UserRole = UserRole.PASSENGER  # default is passenger

# Schema for user response (without password)
class UserRead(BaseModel):
    id: int
    email: EmailStr
    role: UserRole
    is_active: bool

    class Config:
        orm_mode = True

# Optional: schema for login input
class UserLogin(BaseModel):
    email: EmailStr
    password: str

# Optional: schema for login response
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
