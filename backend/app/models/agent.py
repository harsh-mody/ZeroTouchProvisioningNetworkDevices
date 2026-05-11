import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, Boolean
from app.models.base import Base, TimestampMixin, GUID


class Agent(Base, TimestampMixin):
    __tablename__ = "agents"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    tenant_id = Column(GUID, nullable=False)
    name = Column(String(255), nullable=False)
    api_key_hash = Column(String, nullable=False)
    subnet_cidr = Column(String(50), nullable=True)
    last_seen_at = Column(DateTime(timezone=True), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
