import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from datetime import datetime, timezone
from app.database import get_session
from app.models import Agent, Device, Job, JobLog
from app.dependencies import verify_agent_key

router = APIRouter(prefix="/agent", tags=["agent"])


class DeviceCandidate(dict):
    """Device discovery candidate from agent"""
    pass


@router.post("/register")
async def register_agent(
    data: dict, session: AsyncSession = Depends(get_session)
):
    """Agent self-registration (idempotent)"""
    agent_name = data.get("name", "default-agent")
    api_key = data.get("api_key")

    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="api_key required"
        )

    from app.services.auth_service import hash_password

    # Check if agent already exists by name (idempotent)
    stmt = select(Agent).where(Agent.name == agent_name)
    result = await session.execute(stmt)
    existing = result.scalar_one_or_none()

    if existing:
        return {"agent_id": str(existing.id), "status": "already_registered"}

    # Create new agent
    from app.seed.constants import DEFAULT_TENANT_ID
    agent = Agent(
        id=uuid.uuid4(),
        tenant_id=DEFAULT_TENANT_ID,
        name=agent_name,
        api_key_hash=hash_password(api_key),
        is_active=True,
    )
    session.add(agent)
    await session.commit()

    return {"agent_id": str(agent.id), "status": "registered"}


@router.post("/heartbeat")
async def heartbeat(
    agent_info: dict = Depends(verify_agent_key),
    session: AsyncSession = Depends(get_session)
):
    """Agent heartbeat - updates last_seen_at"""
    agent_id = agent_info["agent_id"]

    stmt = (
        update(Agent)
        .where(Agent.id == agent_id)
        .values(last_seen_at=datetime.now(timezone.utc))
    )
    await session.execute(stmt)
    await session.commit()

    return {"status": "ok"}


@router.post("/devices/sync")
async def sync_devices(
    devices_data: list[dict],
    agent_info: dict = Depends(verify_agent_key),
    session: AsyncSession = Depends(get_session)
):
    """Bulk upsert discovered devices from agent"""
    agent_id = agent_info["agent_id"]
    agent = agent_info["agent"]

    for device_data in devices_data:
        ip_address = device_data.get("ip_address")
        if not ip_address:
            continue

        # Find or create device
        stmt = select(Device).where(
            (Device.tenant_id == agent.tenant_id) &
            (Device.ip_address == ip_address)
        )
        result = await session.execute(stmt)
        device = result.scalar_one_or_none()

        if device:
            # Update existing
            device.hostname = device_data.get("hostname")
            device.vendor = device_data.get("vendor")
            device.model = device_data.get("model")
            device.os_version = device_data.get("os_version")
            device.serial_number = device_data.get("serial_number")
            device.status = device_data.get("status", "discovered")
            device.last_seen_at = datetime.now(timezone.utc)
        else:
            # Create new device
            device = Device(
                id=uuid.uuid4(),
                tenant_id=agent.tenant_id,
                agent_id=agent_id,
                ip_address=ip_address,
                hostname=device_data.get("hostname"),
                vendor=device_data.get("vendor"),
                model=device_data.get("model"),
                os_version=device_data.get("os_version"),
                serial_number=device_data.get("serial_number"),
                status=device_data.get("status", "discovered"),
                last_seen_at=datetime.now(timezone.utc),
            )
            session.add(device)

    await session.commit()
    return {"status": "synced", "count": len(devices_data)}


@router.get("/jobs/pending")
async def get_pending_jobs(
    agent_info: dict = Depends(verify_agent_key),
    session: AsyncSession = Depends(get_session)
):
    """Get pending jobs for this agent with full context"""
    from sqlalchemy.orm import joinedload
    agent_id = agent_info["agent_id"]

    stmt = (
        select(Job)
        .where((Job.agent_id == agent_id) & (Job.status == "pending"))
        .options(
            joinedload(Job.device),
            joinedload(Job.template)
        )
    )
    result = await session.execute(stmt)
    jobs = result.unique().scalars().all()

    return {
        "jobs": [
            {
                "id": str(job.id),
                "device_id": str(job.device_id),
                "device_ip": job.device.ip_address,
                "device_hostname": job.device.hostname,
                "device_vendor": job.device.vendor,
                "device_model": job.device.model,
                "device_credentials": {
                    "username": job.device.ssh_credential_id,  # Will be enhanced
                },
                "template_id": str(job.template_id),
                "template_name": job.template.name,
                "template_vendor": job.template.vendor,
                "parameters": job.parameters,
                "rendered_config": job.rendered_config,
            }
            for job in jobs
        ]
    }


@router.post("/jobs/{job_id}/start")
async def start_job(
    job_id: str,
    agent_info: dict = Depends(verify_agent_key),
    session: AsyncSession = Depends(get_session)
):
    """Agent marks job as running, receives full config and device info"""
    from sqlalchemy.orm import joinedload

    stmt = (
        select(Job)
        .where(Job.id == job_id)
        .options(
            joinedload(Job.device),
            joinedload(Job.template)
        )
    )
    result = await session.execute(stmt)
    job = result.unique().scalars().one_or_none()

    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )

    # Update job status
    job.status = "running"
    job.agent_id = agent_info["agent_id"]
    job.started_at = datetime.now(timezone.utc)
    await session.commit()

    return {
        "status": "running",
        "job_id": str(job.id),
        "device_ip": job.device.ip_address,
        "device_hostname": job.device.hostname,
        "device_vendor": job.device.vendor,
        "device_model": job.device.model,
        "template_vendor": job.template.vendor,
        "rendered_config": job.rendered_config or "",
        "parameters": job.parameters,
    }


@router.post("/jobs/{job_id}/complete")
async def complete_job(
    job_id: str,
    data: dict,
    agent_info: dict = Depends(verify_agent_key),
    session: AsyncSession = Depends(get_session)
):
    """Agent reports job completion with status and logs"""
    stmt = select(Job).where(Job.id == job_id)
    result = await session.execute(stmt)
    job = result.scalar_one_or_none()

    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )

    job.status = data.get("status", "completed")
    job.error_message = data.get("error_message")
    job.completed_at = datetime.now(timezone.utc)

    # Store execution output if provided
    if "output" in data:
        # Could store in a separate JobOutput table if needed
        pass

    await session.commit()

    return {"status": "recorded", "job_id": str(job.id)}


@router.post("/jobs/{job_id}/logs")
async def append_job_logs(
    job_id: str,
    logs: list[dict],
    agent_info: dict = Depends(verify_agent_key),
    session: AsyncSession = Depends(get_session)
):
    """Agent appends log lines to job"""
    for log_entry in logs:
        job_log = JobLog(
            job_id=job_id,
            level=log_entry.get("level", "info"),
            message=log_entry.get("message", ""),
        )
        session.add(job_log)

    await session.commit()
    return {"status": "logged"}


@router.post("/jobs/{job_id}/execute")
async def execute_job(
    job_id: str,
    agent_info: dict = Depends(verify_agent_key),
    session: AsyncSession = Depends(get_session)
):
    """
    Agent executes job on device and reports results.
    This is a convenience endpoint that combines start and complete.
    """
    from sqlalchemy.orm import joinedload
    from app.services.job_executor import execute_job_on_device

    stmt = (
        select(Job)
        .where(Job.id == job_id)
        .options(
            joinedload(Job.device),
            joinedload(Job.template)
        )
    )
    result = await session.execute(stmt)
    job = result.unique().scalars().one_or_none()

    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )

    # Mark job as running
    job.status = "running"
    job.agent_id = agent_info["agent_id"]
    job.started_at = datetime.now(timezone.utc)
    await session.commit()

    # Get agent SSH credentials
    agent = agent_info["agent"]

    # Execute job
    exec_result = await execute_job_on_device(
        device_ip=job.device.ip_address,
        device_vendor=job.template.vendor,
        rendered_config=job.rendered_config or "",
        ssh_username=agent.ssh_username or "admin",
        ssh_password=agent.ssh_password,
        ssh_private_key=agent.ssh_private_key,
        ssh_port=agent.ssh_port or 22,
    )

    # Update job with results
    job.status = exec_result.get("status", "failed")
    job.error_message = exec_result.get("error")
    job.completed_at = datetime.now(timezone.utc)
    await session.commit()

    # Store logs
    if exec_result.get("output"):
        for line in exec_result["output"].split("\n"):
            if line.strip():
                job_log = JobLog(
                    job_id=job_id,
                    level="info" if exec_result["success"] else "error",
                    message=line,
                )
                session.add(job_log)
        await session.commit()

    return {
        "job_id": str(job.id),
        "status": exec_result.get("status", "failed"),
        "success": exec_result.get("success", False),
        "error": exec_result.get("error"),
    }
