import uuid
from sqlalchemy import Column, String, ForeignKey, Index
from app.models.base import Base, TimestampMixin, GUID


class DeviceCredential(Base, TimestampMixin):
    """Encrypted credentials for device access (SSH, SNMP, API)"""
    __tablename__ = "device_credentials"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    device_id = Column(GUID, ForeignKey("devices.id", ondelete="CASCADE"), nullable=False)
    tenant_id = Column(GUID, nullable=False)

    # Credential type: ssh, snmp, api
    credential_type = Column(String(20), nullable=False)

    # SSH credentials
    ssh_username = Column(String(100), nullable=True)
    ssh_password = Column(String, nullable=True)  # encrypted
    ssh_enable_password = Column(String, nullable=True)  # encrypted (Cisco enable mode)
    ssh_private_key = Column(String, nullable=True)  # encrypted
    ssh_port = Column(String(10), default="22", nullable=True)

    # SNMP credentials
    snmp_community_read = Column(String(100), nullable=True)
    snmp_community_write = Column(String(100), nullable=True)
    snmp_version = Column(String(10), default="2c", nullable=True)
    snmp_v3_username = Column(String(100), nullable=True)
    snmp_v3_password = Column(String, nullable=True)  # encrypted

    # API credentials
    api_url = Column(String(255), nullable=True)
    api_key = Column(String, nullable=True)  # encrypted
    api_secret = Column(String, nullable=True)  # encrypted

    # Metadata
    description = Column(String(255), nullable=True)
    is_primary = Column(String(1), default="0", nullable=False)  # Primary credential for this type

    __table_args__ = (
        Index("idx_device_credentials_device_id", "device_id"),
        Index("idx_device_credentials_tenant_id", "tenant_id"),
    )
