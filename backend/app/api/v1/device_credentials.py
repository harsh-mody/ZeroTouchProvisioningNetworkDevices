import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_session
from app.models import User, Device, DeviceCredential
from app.dependencies import get_current_user
from app.schemas.device_credential import (
    DeviceCredentialCreate,
    DeviceCredentialUpdate,
    DeviceCredentialResponse,
)
from app.utils.crypto import encrypt, decrypt

router = APIRouter(prefix="/devices/{device_id}/credentials", tags=["device_credentials"])


@router.get("", response_model=list[DeviceCredentialResponse])
async def list_device_credentials(
    device_id: str,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """List all credentials for a device"""
    # Verify device belongs to user's tenant
    stmt = select(Device).where(
        (Device.id == device_id) & (Device.tenant_id == user.tenant_id)
    )
    result = await session.execute(stmt)
    device = result.scalar_one_or_none()

    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )

    # Get credentials
    stmt = select(DeviceCredential).where(DeviceCredential.device_id == device_id)
    result = await session.execute(stmt)
    credentials = result.scalars().all()
    return credentials


@router.post("", response_model=DeviceCredentialResponse)
async def create_device_credential(
    device_id: str,
    data: DeviceCredentialCreate,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Create new device credential"""
    # Verify device belongs to user's tenant
    stmt = select(Device).where(
        (Device.id == device_id) & (Device.tenant_id == user.tenant_id)
    )
    result = await session.execute(stmt)
    device = result.scalar_one_or_none()

    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )

    credential = DeviceCredential(
        id=uuid.uuid4(),
        device_id=device_id,
        tenant_id=user.tenant_id,
        credential_type=data.credential_type,
        description=data.description,
        is_primary=data.is_primary,
    )

    # Store SSH credentials
    if data.ssh_data:
        credential.ssh_username = data.ssh_data.ssh_username
        credential.ssh_password = encrypt(data.ssh_data.ssh_password) if data.ssh_data.ssh_password else None
        credential.ssh_enable_password = encrypt(data.ssh_data.ssh_enable_password) if data.ssh_data.ssh_enable_password else None
        credential.ssh_private_key = encrypt(data.ssh_data.ssh_private_key) if data.ssh_data.ssh_private_key else None
        credential.ssh_port = data.ssh_data.ssh_port

    # Store SNMP credentials
    if data.snmp_data:
        credential.snmp_community_read = data.snmp_data.snmp_community_read
        credential.snmp_community_write = data.snmp_data.snmp_community_write
        credential.snmp_version = data.snmp_data.snmp_version
        credential.snmp_v3_username = data.snmp_data.snmp_v3_username
        credential.snmp_v3_password = encrypt(data.snmp_data.snmp_v3_password) if data.snmp_data.snmp_v3_password else None

    # Store API credentials
    if data.api_data:
        credential.api_url = data.api_data.api_url
        credential.api_key = encrypt(data.api_data.api_key) if data.api_data.api_key else None
        credential.api_secret = encrypt(data.api_data.api_secret) if data.api_data.api_secret else None

    session.add(credential)
    await session.commit()
    return credential


@router.get("/{credential_id}", response_model=DeviceCredentialResponse)
async def get_device_credential(
    device_id: str,
    credential_id: str,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get device credential by ID"""
    # Verify device belongs to user's tenant
    stmt = select(Device).where(
        (Device.id == device_id) & (Device.tenant_id == user.tenant_id)
    )
    result = await session.execute(stmt)
    device = result.scalar_one_or_none()

    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )

    stmt = select(DeviceCredential).where(DeviceCredential.id == credential_id)
    result = await session.execute(stmt)
    credential = result.scalar_one_or_none()

    if not credential or credential.device_id != device_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Credential not found"
        )

    return credential


@router.patch("/{credential_id}", response_model=DeviceCredentialResponse)
async def update_device_credential(
    device_id: str,
    credential_id: str,
    data: DeviceCredentialUpdate,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Update device credential"""
    stmt = select(DeviceCredential).where(DeviceCredential.id == credential_id)
    result = await session.execute(stmt)
    credential = result.scalar_one_or_none()

    if not credential or credential.device_id != device_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Credential not found"
        )

    if data.description is not None:
        credential.description = data.description
    if data.is_primary is not None:
        credential.is_primary = data.is_primary

    if data.ssh_data:
        if data.ssh_data.ssh_username is not None:
            credential.ssh_username = data.ssh_data.ssh_username
        if data.ssh_data.ssh_password is not None:
            credential.ssh_password = encrypt(data.ssh_data.ssh_password)
        if data.ssh_data.ssh_enable_password is not None:
            credential.ssh_enable_password = encrypt(data.ssh_data.ssh_enable_password)
        if data.ssh_data.ssh_private_key is not None:
            credential.ssh_private_key = encrypt(data.ssh_data.ssh_private_key)
        if data.ssh_data.ssh_port is not None:
            credential.ssh_port = data.ssh_data.ssh_port

    if data.snmp_data:
        if data.snmp_data.snmp_community_read is not None:
            credential.snmp_community_read = data.snmp_data.snmp_community_read
        if data.snmp_data.snmp_community_write is not None:
            credential.snmp_community_write = data.snmp_data.snmp_community_write

    if data.api_data:
        if data.api_data.api_url is not None:
            credential.api_url = data.api_data.api_url
        if data.api_data.api_key is not None:
            credential.api_key = encrypt(data.api_data.api_key)
        if data.api_data.api_secret is not None:
            credential.api_secret = encrypt(data.api_data.api_secret)

    await session.commit()
    return credential


@router.delete("/{credential_id}")
async def delete_device_credential(
    device_id: str,
    credential_id: str,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Delete device credential"""
    stmt = select(DeviceCredential).where(DeviceCredential.id == credential_id)
    result = await session.execute(stmt)
    credential = result.scalar_one_or_none()

    if not credential or credential.device_id != device_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Credential not found"
        )

    await session.delete(credential)
    await session.commit()
    return {"status": "deleted"}
