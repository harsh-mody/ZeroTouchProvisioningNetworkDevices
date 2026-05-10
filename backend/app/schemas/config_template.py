from pydantic import BaseModel, ConfigDict
from datetime import datetime
from uuid import UUID


class TemplateCreate(BaseModel):
    name: str
    slug: str
    vendor: str
    description: str | None = None
    template_body: str
    parameters_schema: dict = {}


class TemplateUpdate(BaseModel):
    description: str | None = None
    template_body: str | None = None
    parameters_schema: dict | None = None


class TemplateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    slug: str
    vendor: str
    description: str | None
    is_builtin: bool
    version: int
    parameters_schema: dict
    created_at: datetime


class TemplateDetailResponse(TemplateResponse):
    template_body: str
