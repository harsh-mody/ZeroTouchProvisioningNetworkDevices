import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_session
from app.models import User, ConfigTemplate
from app.dependencies import get_current_user
from app.services.template_service import TemplateService
from app.schemas.config_template import (
    TemplateCreate,
    TemplateUpdate,
    TemplateResponse,
    TemplateDetailResponse,
)

router = APIRouter(prefix="/templates", tags=["templates"])


@router.get("", response_model=list[TemplateResponse])
async def list_templates(
    vendor: str | None = None,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """List all templates for user's tenant"""
    templates = await TemplateService.list_templates(
        session, str(user.tenant_id), vendor=vendor
    )
    return templates


@router.post("", response_model=TemplateDetailResponse)
async def create_template(
    data: TemplateCreate,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Create new template"""
    template = ConfigTemplate(
        id=uuid.uuid4(),
        tenant_id=user.tenant_id,
        name=data.name,
        slug=data.slug,
        vendor=data.vendor,
        description=data.description,
        template_body=data.template_body,
        parameters_schema=data.parameters_schema,
        is_builtin=False,
        created_by=user.id,
    )
    session.add(template)
    await session.commit()
    return template


@router.get("/{template_id}", response_model=TemplateDetailResponse)
async def get_template(
    template_id: str,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get template by ID"""
    template = await TemplateService.get_template_by_id(session, template_id)
    if not template or str(template.tenant_id) != str(user.tenant_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    return template


@router.put("/{template_id}", response_model=TemplateDetailResponse)
async def update_template(
    template_id: str,
    data: TemplateUpdate,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Update template (creates new version)"""
    template = await TemplateService.get_template_by_id(session, template_id)
    if not template or str(template.tenant_id) != str(user.tenant_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )

    if template.is_builtin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot edit builtin templates"
        )

    # Create new version
    new_template = ConfigTemplate(
        id=uuid.uuid4(),
        tenant_id=template.tenant_id,
        name=template.name,
        slug=template.slug,
        vendor=template.vendor,
        description=data.description or template.description,
        template_body=data.template_body or template.template_body,
        parameters_schema=data.parameters_schema or template.parameters_schema,
        version=template.version + 1,
        created_by=user.id,
    )
    session.add(new_template)
    await session.commit()
    return new_template


@router.delete("/{template_id}")
async def delete_template(
    template_id: str,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Soft delete template"""
    template = await TemplateService.get_template_by_id(session, template_id)
    if not template or str(template.tenant_id) != str(user.tenant_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )

    if template.is_builtin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot delete builtin templates"
        )

    from datetime import datetime, timezone
    template.deleted_at = datetime.now(timezone.utc)
    await session.commit()
    return {"status": "deleted"}
