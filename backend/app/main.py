from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine
from app.models.base import Base
from app.config import settings
import uuid

app = FastAPI(title="ZTP Platform API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Note: Database migrations and seeding handled via CLI:
# alembic upgrade head
# python3 -c "import asyncio; from app.database import AsyncSessionLocal; from app.seed.builtin_templates import seed_builtin_templates; asyncio.run(seed_builtin_templates(AsyncSessionLocal()))"


@app.get("/health")
async def health():
    return {"status": "ok"}


from app.api.v1 import router as api_v1_router

app.include_router(api_v1_router, prefix="/api/v1")
