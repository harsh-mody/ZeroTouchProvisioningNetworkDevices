from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_session
from app.models import User, Job, JobLog, Device
from app.dependencies import get_current_user
from app.services.job_service import JobService
from app.schemas.job import JobCreate, JobResponse, JobDetailResponse, JobLogResponse

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.get("", response_model=list[JobResponse])
async def list_jobs(
    status: str | None = None,
    limit: int = 100,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """List all jobs for user's tenant"""
    jobs = await JobService.list_jobs(
        session, str(user.tenant_id), status=status, limit=limit
    )
    return jobs


@router.post("", response_model=JobDetailResponse)
async def create_job(
    data: JobCreate,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Create new provisioning job"""
    # Verify device belongs to user's tenant
    device = await session.get(Device, data.device_id)
    if not device or str(device.tenant_id) != str(user.tenant_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )

    try:
        job = await JobService.create_job(
            session,
            str(user.tenant_id),
            data.device_id,
            data.template_id,
            data.parameters,
            str(user.id),
        )
        return job
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{job_id}", response_model=JobDetailResponse)
async def get_job(
    job_id: str,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get job by ID"""
    job = await JobService.get_job_by_id(session, job_id)
    if not job or str(job.tenant_id) != str(user.tenant_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    return job


@router.get("/{job_id}/logs", response_model=list[JobLogResponse])
async def get_job_logs(
    job_id: str,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get logs for a job"""
    job = await JobService.get_job_by_id(session, job_id)
    if not job or str(job.tenant_id) != str(user.tenant_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )

    stmt = select(JobLog).where(JobLog.job_id == job_id)
    result = await session.execute(stmt)
    logs = result.scalars().all()
    return logs


@router.post("/{job_id}/cancel")
async def cancel_job(
    job_id: str,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Cancel a pending job"""
    job = await JobService.get_job_by_id(session, job_id)
    if not job or str(job.tenant_id) != str(user.tenant_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )

    if job.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only cancel pending jobs"
        )

    await JobService.update_job_status(session, job_id, "cancelled")
    return {"status": "cancelled"}
