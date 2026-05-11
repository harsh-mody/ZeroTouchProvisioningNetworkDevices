from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class SSHCredentialData(BaseModel):
    ssh_username: Optional[str] = None
    ssh_password: Optional[str] = None
    ssh_enable_password: Optional[str] = None
    ssh_private_key: Optional[str] = None
    ssh_port: str = "22"


class SNMPCredentialData(BaseModel):
    snmp_community_read: Optional[str] = None
    snmp_community_write: Optional[str] = None
    snmp_version: str = "2c"
    snmp_v3_username: Optional[str] = None
    snmp_v3_password: Optional[str] = None


class APICredentialData(BaseModel):
    api_url: Optional[str] = None
    api_key: Optional[str] = None
    api_secret: Optional[str] = None


class DeviceCredentialCreate(BaseModel):
    credential_type: str = Field(..., title="Credential Type (ssh, snmp, api)")
    description: Optional[str] = None
    is_primary: bool = False
    ssh_data: Optional[SSHCredentialData] = None
    snmp_data: Optional[SNMPCredentialData] = None
    api_data: Optional[APICredentialData] = None


class DeviceCredentialUpdate(BaseModel):
    description: Optional[str] = None
    is_primary: Optional[bool] = None
    ssh_data: Optional[SSHCredentialData] = None
    snmp_data: Optional[SNMPCredentialData] = None
    api_data: Optional[APICredentialData] = None


class DeviceCredentialResponse(BaseModel):
    id: str
    device_id: str
    credential_type: str
    description: Optional[str]
    is_primary: bool
    ssh_username: Optional[str] = None
    snmp_community_read: Optional[str] = None
    api_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
