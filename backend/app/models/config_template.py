import uuid
from sqlalchemy import Column, String, Integer, Boolean, UUID, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from app.models.base import Base, TimestampMixin


class ConfigTemplate(Base, TimestampMixin):
    __tablename__ = "config_templates"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), nullable=False)
    name = Column(String(255), nullable=False)
    slug = Column(String(100), nullable=False)
    vendor = Column(String(50), nullable=False)
    description = Column(String, nullable=True)
    is_builtin = Column(Boolean, default=False, nullable=False)
    template_body = Column(String, nullable=False)
    parameters_schema = Column(JSONB, default={}, nullable=False)
    version = Column(Integer, default=1, nullable=False)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)

    __table_args__ = (
        UniqueConstraint(
            "tenant_id", "slug", "vendor", "version", name="uq_tenant_slug_vendor_version"
        ),
    )
