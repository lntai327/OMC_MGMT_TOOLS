from sqlalchemy import BigInteger, Boolean, String
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base, TimestampMixin
from app.core.timezone import isoformat_vietnam
from app.constant import constant as SC


class UserMd(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(50), default="operator", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    def to_dict(self) -> dict:
        return {
            SC.K_ID: self.id,
            "username": self.username,
            "role": self.role,
            "is_active": self.is_active,
            SC.K_CREATE_AT: isoformat_vietnam(self.create_at) if self.create_at else None,
            SC.K_UPDATE_AT: isoformat_vietnam(self.update_at) if self.update_at else None,
        }

