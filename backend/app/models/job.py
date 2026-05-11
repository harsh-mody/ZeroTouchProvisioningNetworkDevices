import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, JSON
from app.models.base import Base, TimestampMixin, GUID


class Job(Base, TimestampMixin):
    __tablename__ = "jobs"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    tenant_id = Column(GUID, nullable=False)
    device_id = Column(GUID, ForeignKey("devices.id"), nullable=False)
    template_id = Column(
        GUID, ForeignKey("config_templates.id"), nullable=False
    )
    agent_id = Column(GUID, ForeignKey("agents.id"), nullable=True)
    created_by = Column(GUID, ForeignKey("users.id"), nullable=True)
    status = Column(String(30), default="pending", nullable=False)
    parameters = Column(JSON, default={}, nullable=False)
    rendered_config = Column(String, nullable=True)
    error_message = Column(String, nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
