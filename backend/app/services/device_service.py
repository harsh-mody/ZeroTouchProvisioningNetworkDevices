import uuid
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import Device


class DeviceService:
    @staticmethod
    async def get_device_by_id(session: AsyncSession, device_id: str) -> Device:
        """Fetch device by ID"""
        stmt = select(Device).where(Device.id == device_id)
        result = await session.execute(stmt)
        return result.scalar_one_or_none()

    @staticmethod
    async def list_devices(
        session: AsyncSession,
        tenant_id: str,
        vendor: str = None,
        status: str = None,
        agent_id: str = None,
        limit: int = 100,
    ) -> list[Device]:
        """List devices with optional filters"""
        stmt = (
            select(Device)
            .where(
                (Device.tenant_id == tenant_id) &
                (Device.deleted_at == None)
            )
            .order_by(Device.created_at.desc())
            .limit(limit)
        )
        if vendor:
            stmt = stmt.where(Device.vendor == vendor)
        if status:
            stmt = stmt.where(Device.status == status)
        if agent_id:
            stmt = stmt.where(Device.agent_id == agent_id)

        result = await session.execute(stmt)
        return result.scalars().all()

    @staticmethod
    async def update_device(
        session: AsyncSession, device_id: str, **updates
    ) -> Device:
        """Update device fields"""
        device = await DeviceService.get_device_by_id(session, device_id)
        if not device:
            raise ValueError("Device not found")

        for key, value in updates.items():
            if hasattr(device, key):
                setattr(device, key, value)

        await session.commit()
        return device

    @staticmethod
    async def soft_delete_device(session: AsyncSession, device_id: str) -> Device:
        """Soft delete device"""
        device = await DeviceService.get_device_by_id(session, device_id)
        if not device:
            raise ValueError("Device not found")

        device.deleted_at = datetime.now(timezone.utc)
        await session.commit()
        return device
