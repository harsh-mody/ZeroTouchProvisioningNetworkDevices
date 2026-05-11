from fastapi import APIRouter
from app.api.v1.auth import router as auth_router
from app.api.v1.agent_gateway import router as agent_router
from app.api.v1.agents import router as agents_router
from app.api.v1.devices import router as devices_router
from app.api.v1.device_credentials import router as device_credentials_router
from app.api.v1.templates import router as templates_router
from app.api.v1.jobs import router as jobs_router

router = APIRouter()

router.include_router(auth_router)
router.include_router(agent_router)
router.include_router(agents_router)
router.include_router(devices_router)
router.include_router(device_credentials_router)
router.include_router(templates_router)
router.include_router(jobs_router)
