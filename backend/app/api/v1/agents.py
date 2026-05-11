import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_session
from app.models import User, Agent
from app.dependencies import get_current_user
from app.schemas.agent import AgentCreate, AgentUpdate, AgentResponse, AgentDetailResponse
from app.utils.crypto import encrypt, decrypt

router = APIRouter(prefix="/agents", tags=["agents"])


@router.get("", response_model=list[AgentResponse])
async def list_agents(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """List all agents for user's tenant"""
    stmt = select(Agent).where(Agent.tenant_id == user.tenant_id)
    result = await session.execute(stmt)
    agents = result.scalars().all()
    return agents


@router.post("", response_model=AgentDetailResponse)
async def create_agent(
    data: AgentCreate,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Create new agent with SSH configuration"""
    agent = Agent(
        id=uuid.uuid4(),
        tenant_id=user.tenant_id,
        name=data.name,
        subnet_cidr=data.subnet_cidr,
        ssh_username=data.ssh_username,
        ssh_password=encrypt(data.ssh_password) if data.ssh_password else None,
        ssh_private_key=encrypt(data.ssh_private_key) if data.ssh_private_key else None,
        ssh_port=data.ssh_port,
        supported_protocols=data.supported_protocols,
        capabilities={
            "ssh": {"enabled": "ssh" in data.supported_protocols},
            "snmp": {"enabled": False},
            "api": {"enabled": False},
        },
        is_active=True,
    )
    from app.services.auth_service import hash_password
    agent.api_key_hash = hash_password(str(uuid.uuid4()))

    session.add(agent)
    await session.commit()
    return agent


@router.get("/{agent_id}", response_model=AgentDetailResponse)
async def get_agent(
    agent_id: str,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get agent by ID"""
    stmt = select(Agent).where(
        (Agent.id == agent_id) & (Agent.tenant_id == user.tenant_id)
    )
    result = await session.execute(stmt)
    agent = result.scalar_one_or_none()

    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    return agent


@router.patch("/{agent_id}", response_model=AgentDetailResponse)
async def update_agent(
    agent_id: str,
    data: AgentUpdate,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Update agent SSH configuration"""
    stmt = select(Agent).where(
        (Agent.id == agent_id) & (Agent.tenant_id == user.tenant_id)
    )
    result = await session.execute(stmt)
    agent = result.scalar_one_or_none()

    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )

    if data.name is not None:
        agent.name = data.name
    if data.subnet_cidr is not None:
        agent.subnet_cidr = data.subnet_cidr
    if data.ssh_username is not None:
        agent.ssh_username = data.ssh_username
    if data.ssh_password is not None:
        agent.ssh_password = encrypt(data.ssh_password)
    if data.ssh_private_key is not None:
        agent.ssh_private_key = encrypt(data.ssh_private_key)
    if data.ssh_port is not None:
        agent.ssh_port = data.ssh_port
    if data.supported_protocols is not None:
        agent.supported_protocols = data.supported_protocols
    if data.is_active is not None:
        agent.is_active = data.is_active

    await session.commit()
    return agent


@router.delete("/{agent_id}")
async def delete_agent(
    agent_id: str,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Delete agent"""
    stmt = select(Agent).where(
        (Agent.id == agent_id) & (Agent.tenant_id == user.tenant_id)
    )
    result = await session.execute(stmt)
    agent = result.scalar_one_or_none()

    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )

    await session.delete(agent)
    await session.commit()
    return {"status": "deleted"}
