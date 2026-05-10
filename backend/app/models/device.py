import uuid
from sqlalchemy import Column, String, DateTime, UUID, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import INET, MACADDR
from app.models.base import Base, TimestampMixin


class Device(Base, TimestampMixin):
    __tablename__ = "devices"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), nullable=False)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id"), nullable=True)
    hostname = Column(String(255), nullable=True)
    ip_address = Column(INET, nullable=False)
    mac_address = Column(MACADDR, nullable=True)
    vendor = Column(String(50), nullable=True)
    model = Column(String(100), nullable=True)
    os_version = Column(String(100), nullable=True)
    serial_number = Column(String(100), nullable=True)
    status = Column(String(30), default="discovered", nullable=False)
    ssh_credential_id = Column(UUID(as_uuid=True), nullable=True)
    snmp_community = Column(String(100), nullable=True)
    last_seen_at = Column(DateTime(timezone=True), nullable=True)
    notes = Column(String, nullable=True)

    __table_args__ = (UniqueConstraint("tenant_id", "ip_address", name="uq_tenant_ip"),)
