import uuid
from datetime import datetime
from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.types import TypeDecorator, CHAR, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from app.core.timezone import now_vietnam


class Base(DeclarativeBase):
    """Base declarative class for all models."""
    pass


class SysBase(DeclarativeBase):
    """Base declarative class for system database ('sys') models."""
    pass


class GUID(TypeDecorator):
    """Platform-independent GUID/UUID type.
    Uses PostgreSQL's native UUID type, otherwise uses CHAR(36).
    """
    impl = CHAR
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == "postgresql":
            return dialect.type_descriptor(PG_UUID(as_uuid=True))
        else:
            return dialect.type_descriptor(CHAR(36))

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        elif dialect.name == "postgresql":
            return str(value)
        else:
            if isinstance(value, uuid.UUID):
                return str(value)
            else:
                return str(uuid.UUID(str(value)))

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        if isinstance(value, uuid.UUID):
            return value
        return uuid.UUID(str(value))


class TimestampMixin:
    """Mixin providing create_at and update_at timestamps."""
    create_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=now_vietnam,
        server_default=func.now(),
        nullable=False,
    )
    update_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=now_vietnam,
        onupdate=now_vietnam,
        server_default=func.now(),
        nullable=False,
    )

