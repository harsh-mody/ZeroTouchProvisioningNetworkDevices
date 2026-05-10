import os
import logging
from pathlib import Path
from ztp_agent.client.backend_client import BackendClient
from ztp_agent.config import settings

logger = logging.getLogger(__name__)

AGENT_ID_FILE = Path.home() / ".ztp_agent_id"


def get_or_create_agent_id() -> str:
    """Get saved agent ID or create new one"""
    if AGENT_ID_FILE.exists():
        agent_id = AGENT_ID_FILE.read_text().strip()
        logger.info(f"Using saved agent ID: {agent_id}")
        return agent_id

    # Generate new agent ID on first run
    import secrets
    agent_id = secrets.token_hex(8)
    AGENT_ID_FILE.write_text(agent_id)
    logger.info(f"Created new agent ID: {agent_id}")
    return agent_id


def register_with_backend() -> str:
    """Register agent with backend, return agent_id"""
    import uuid

    agent_id = get_or_create_agent_id()

    try:
        client = BackendClient(settings.api_key)
        response = client.register(settings.agent_name, settings.api_key)

        if response.get("status") in ["registered", "already_registered"]:
            backend_agent_id = response.get("agent_id")
            logger.info(f"Agent registered with backend: {backend_agent_id}")
            return backend_agent_id
        else:
            logger.error(f"Registration failed: {response}")
            return None

    except Exception as e:
        logger.error(f"Failed to register with backend: {e}")
        return None
