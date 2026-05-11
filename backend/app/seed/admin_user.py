import asyncio
import uuid
from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models.user import User
from app.services.auth_service import hash_password
from app.seed.constants import DEFAULT_TENANT_ID


async def seed_admin_user():
    """Create default admin user if it doesn't exist"""
    async with AsyncSessionLocal() as session:
        # Check if admin user already exists
        result = await session.execute(
            select(User).where(User.email == "admin@example.com")
        )
        existing_user = result.scalar_one_or_none()

        if existing_user:
            print("✓ Admin user already exists")
            return

        # Create admin user
        admin_user = User(
            id=uuid.uuid4(),
            tenant_id=DEFAULT_TENANT_ID,
            email="admin@example.com",
            full_name="Administrator",
            hashed_password=hash_password("admin123"),
            is_active=True,
            is_superuser=True,
        )

        session.add(admin_user)
        await session.commit()
        print("✓ Admin user created: admin@example.com / admin123")


if __name__ == "__main__":
    asyncio.run(seed_admin_user())
