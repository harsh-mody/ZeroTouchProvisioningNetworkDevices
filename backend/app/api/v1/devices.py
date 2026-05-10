from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_session
from app.models import User, Device
from app.dependencies import get_current_user
from app.services.device_service import DeviceService
from app.schemas.device import DeviceResponse, DeviceUpdate

router = APIRouter(prefix="/devices", tags=["devices"])


@router.get("", response_model=list[DeviceResponse])
async def list_devices(
    vendor: str | None = None,
    status: str | None = None,
    limit: int = 100,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """List all devices for current user's tenant"""
    devices = await DeviceService.list_devices(
        session, str(user.tenant_id), vendor=vendor, status=status, limit=limit
    )
    return devices


@router.get("/{device_id}", response_model=DeviceResponse)
async def get_device(
    device_id: str,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get device by ID"""
    device = await DeviceService.get_device_by_id(session, device_id)
    if not device or str(device.tenant_id) != str(user.tenant_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    return device


@router.patch("/{device_id}", response_model=DeviceResponse)
async def update_device(
    device_id: str,
    data: DeviceUpdate,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Update device"""
    device = await DeviceService.get_device_by_id(session, device_id)
    if not device or str(device.tenant_id) != str(user.tenant_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )

    updated = await DeviceService.update_device(
        session, device_id, **data.model_dump(exclude_unset=True)
    )
    return updated


@router.delete("/{device_id}")
async def delete_device(
    device_id: str,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Soft delete device"""
    device = await DeviceService.get_device_by_id(session, device_id)
    if not device or str(device.tenant_id) != str(user.tenant_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )

    await DeviceService.soft_delete_device(session, device_id)
    return {"status": "deleted"}
