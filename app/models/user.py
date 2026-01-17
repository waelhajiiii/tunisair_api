from sqlalchemy import Column, Integer, String, Boolean, Enum
from sqlalchemy.orm import declarative_base
import enum

from app.database import Base  # keep your DB Base import

# Define roles as an Enum
class UserRole(str, enum.Enum):
    PASSENGER = "passenger"
    ADMIN = "admin"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(UserRole), default=UserRole.PASSENGER, nullable=False)
    is_active = Column(Boolean, default=True)
