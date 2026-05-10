from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_session
from app.services.auth_service import decode_token
from app.models import User

security = HTTPBearer()


async def get_current_user(
    session: AsyncSession = Depends(get_session),
    credentials = Depends(security),
) -> User:
    token = credentials.credentials
    payload = decode_token(token)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
        )

    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
        )

    from sqlalchemy import select

    stmt = select(User).where(User.id == user_id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()

    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )

    return user


async def verify_agent_key(
    session: AsyncSession = Depends(get_session),
    credentials = Depends(security),
) -> dict:
    api_key = credentials.credentials
    from app.models import Agent
    from sqlalchemy import select
    from app.services.auth_service import verify_password

    stmt = select(Agent).where(Agent.is_active == True)
    result = await session.execute(stmt)
    agent = result.scalar_one_or_none()

    if agent is None or not verify_password(api_key, agent.api_key_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid agent API key",
        )

    return {"agent_id": str(agent.id), "agent": agent}
