from pydantic import BaseModel, ConfigDict
from datetime import datetime
from uuid import UUID


class DeviceCreate(BaseModel):
    hostname: str | None = None
    vendor: str | None = None
    ip_address: str


class DeviceUpdate(BaseModel):
    hostname: str | None = None
    notes: str | None = None
    snmp_community: str | None = None


class DeviceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    ip_address: str
    hostname: str | None
    vendor: str | None
    model: str | None
    os_version: str | None
    status: str
    last_seen_at: datetime | None
    created_at: datetime
