from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class AgentCreate(BaseModel):
    name: str = Field(..., title="Agent Name")
    subnet_cidr: Optional[str] = Field(None, title="Subnet CIDR")
    ssh_username: Optional[str] = Field(None, title="SSH Username")
    ssh_password: Optional[str] = Field(None, title="SSH Password")
    ssh_private_key: Optional[str] = Field(None, title="SSH Private Key")
    ssh_port: int = Field(22, title="SSH Port")
    supported_protocols: list[str] = Field(["ssh"], title="Supported Protocols")


class AgentUpdate(BaseModel):
    name: Optional[str] = None
    subnet_cidr: Optional[str] = None
    ssh_username: Optional[str] = None
    ssh_password: Optional[str] = None
    ssh_private_key: Optional[str] = None
    ssh_port: Optional[int] = None
    supported_protocols: Optional[list[str]] = None
    is_active: Optional[bool] = None


class AgentResponse(BaseModel):
    id: str
    tenant_id: str
    name: str
    subnet_cidr: Optional[str]
    ssh_username: Optional[str]
    ssh_port: int
    supported_protocols: list[str]
    is_active: bool
    last_seen_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AgentDetailResponse(AgentResponse):
    capabilities: dict
