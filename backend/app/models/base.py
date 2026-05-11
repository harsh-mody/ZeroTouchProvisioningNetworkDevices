from datetime import datetime
from typing import Any, Optional
import uuid
from sqlalchemy import Column, DateTime, func, String, TypeDecorator, Uuid
from sqlalchemy.orm import DeclarativeBase, declared_attr


class GUID(TypeDecorator):
    """Platform-independent GUID type that uses BINARY(16) or VARCHAR(36)."""
    impl = String
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(Uuid())
        return dialect.type_descriptor(String(36))

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        if isinstance(value, uuid.UUID):
            if dialect.name == 'postgresql':
                return value
            return str(value)
        if isinstance(value, str):
            return value
        raise TypeError(f"Expected uuid.UUID or str, got {type(value)}")

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        if isinstance(value, uuid.UUID):
            return value
        return uuid.UUID(value)


class TimestampMixin:
    @declared_attr
    def created_at(cls):
        return Column(DateTime(timezone=True), default=func.now(), nullable=False)

    @declared_attr
    def updated_at(cls):
        return Column(
            DateTime(timezone=True),
            default=func.now(),
            onupdate=func.now(),
            nullable=False,
        )

    @declared_attr
    def deleted_at(cls):
        return Column(DateTime(timezone=True), nullable=True)


class Base(DeclarativeBase):
    __allow_unmapped__ = True
