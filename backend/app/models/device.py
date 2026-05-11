import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, UniqueConstraint
from app.models.base import Base, TimestampMixin, GUID


class Device(Base, TimestampMixin):
    __tablename__ = "devices"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    tenant_id = Column(GUID, nullable=False)
    agent_id = Column(GUID, ForeignKey("agents.id"), nullable=True)
    hostname = Column(String(255), nullable=True)
    ip_address = Column(String(50), nullable=False)
    mac_address = Column(String(17), nullable=True)
    vendor = Column(String(50), nullable=True)
    model = Column(String(100), nullable=True)
    os_version = Column(String(100), nullable=True)
    serial_number = Column(String(100), nullable=True)
    status = Column(String(30), default="discovered", nullable=False)
    ssh_credential_id = Column(GUID, nullable=True)
    snmp_community = Column(String(100), nullable=True)
    last_seen_at = Column(DateTime(timezone=True), nullable=True)
    notes = Column(String, nullable=True)

    __table_args__ = (UniqueConstraint("tenant_id", "ip_address", name="uq_tenant_ip"),)
