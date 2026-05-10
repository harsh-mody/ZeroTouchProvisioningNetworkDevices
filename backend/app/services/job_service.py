import uuid
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import Job, Device, ConfigTemplate
from app.services.template_service import TemplateService


class JobService:
    @staticmethod
    async def create_job(
        session: AsyncSession,
        tenant_id: str,
        device_id: str,
        template_id: str,
        parameters: dict,
        created_by: str = None,
    ) -> Job:
        """Create a new provisioning job with template rendering"""

        # Fetch template
        template = await TemplateService.get_template_by_id(session, template_id)
        if not template:
            raise ValueError("Template not found")

        # Validate parameters against schema
        if not TemplateService.validate_parameters(
            template.parameters_schema, parameters
        ):
            raise ValueError("Parameters do not match template schema")

        # Render template
        rendered_config = TemplateService.render_template(
            template.template_body, parameters
        )

        # Create job
        job = Job(
            id=uuid.uuid4(),
            tenant_id=tenant_id,
            device_id=device_id,
            template_id=template_id,
            created_by=created_by,
            status="pending",
            parameters=parameters,
            rendered_config=rendered_config,
        )
        session.add(job)
        await session.commit()
        return job

    @staticmethod
    async def get_job_by_id(session: AsyncSession, job_id: str) -> Job:
        """Fetch job by ID"""
        stmt = select(Job).where(Job.id == job_id)
        result = await session.execute(stmt)
        return result.scalar_one_or_none()

    @staticmethod
    async def list_jobs(
        session: AsyncSession, tenant_id: str, status: str = None, limit: int = 100
    ) -> list[Job]:
        """List jobs, optionally filtered by status"""
        stmt = (
            select(Job)
            .where(
                (Job.tenant_id == tenant_id) &
                (Job.deleted_at == None)
            )
            .order_by(Job.created_at.desc())
            .limit(limit)
        )
        if status:
            stmt = stmt.where(Job.status == status)
        result = await session.execute(stmt)
        return result.scalars().all()

    @staticmethod
    async def update_job_status(
        session: AsyncSession, job_id: str, status: str
    ) -> Job:
        """Update job status (atomic)"""
        job = await JobService.get_job_by_id(session, job_id)
        if not job:
            raise ValueError("Job not found")

        job.status = status
        if status == "running":
            job.started_at = datetime.now(timezone.utc)
        elif status in ["success", "failed", "cancelled"]:
            job.completed_at = datetime.now(timezone.utc)

        await session.commit()
        return job
