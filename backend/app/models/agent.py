import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, Boolean, JSON, Integer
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

    # SSH configuration for device access
    ssh_username = Column(String(100), nullable=True)
    ssh_password = Column(String, nullable=True)  # encrypted
    ssh_private_key = Column(String, nullable=True)  # encrypted
    ssh_port = Column(Integer, default=22, nullable=False)

    # Capabilities
    supported_protocols = Column(JSON, default=["ssh"], nullable=False)
    capabilities = Column(JSON, default={}, nullable=False)
