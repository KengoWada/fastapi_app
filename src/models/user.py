from sqlalchemy import DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, declarative_base, mapped_column

from .base import BaseModel


class User(BaseModel):
    __tablename__ = "users"

    username: Mapped[str] = mapped_column(String(50), nullable=False)
    email: Mapped[str] = mapped_column(String(100), nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
