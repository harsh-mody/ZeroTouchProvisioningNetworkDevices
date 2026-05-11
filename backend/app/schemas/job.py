from pydantic import BaseModel, ConfigDict
from datetime import datetime
from uuid import UUID


class JobCreate(BaseModel):
    device_id: str
    template_id: str
    parameters: dict = {}


class JobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    device_id: UUID
    template_id: UUID
    status: str
    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None


class JobDetailResponse(JobResponse):
    rendered_config: str | None
    error_message: str | None
    parameters: dict


class JobLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    level: str
    message: str
    logged_at: datetime


class AgentJobResponse(BaseModel):
    """Job response for agent polling"""
    id: str
    device_id: str
    device_ip: str
    device_hostname: str | None
    device_vendor: str | None
    device_model: str | None
    device_credentials: dict
    template_id: str
    template_name: str
    template_vendor: str
    parameters: dict
    rendered_config: str | None


class JobCompleteRequest(BaseModel):
    """Agent job completion request"""
    status: str  # completed, failed
    error_message: str | None = None
    output: str | None = None  # Execution output/logs
