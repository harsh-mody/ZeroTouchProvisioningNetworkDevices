import uuid
from sqlalchemy import Column, String, Integer, Boolean, ForeignKey, UniqueConstraint, JSON
from app.models.base import Base, TimestampMixin, GUID


class ConfigTemplate(Base, TimestampMixin):
    __tablename__ = "config_templates"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    tenant_id = Column(GUID, nullable=False)
    name = Column(String(255), nullable=False)
    slug = Column(String(100), nullable=False)
    vendor = Column(String(50), nullable=False)
    description = Column(String, nullable=True)
    is_builtin = Column(Boolean, default=False, nullable=False)
    template_body = Column(String, nullable=False)
    parameters_schema = Column(JSON, default={}, nullable=False)
    version = Column(Integer, default=1, nullable=False)
    created_by = Column(GUID, ForeignKey("users.id"), nullable=True)

    __table_args__ = (
        UniqueConstraint(
            "tenant_id", "slug", "vendor", "version", name="uq_tenant_slug_vendor_version"
        ),
    )
