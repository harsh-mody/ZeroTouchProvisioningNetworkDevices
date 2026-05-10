#!/usr/bin/env python3
import logging
import sys
from ztp_agent.config import settings
from ztp_agent.registration import register_with_backend
from ztp_agent.poller import AgentPoller

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)


def main():
    """Main agent entry point"""
    logger.info("ZTP Agent starting")
    logger.info(f"Backend URL: {settings.backend_url}")
    logger.info(f"Agent Name: {settings.agent_name}")
    logger.info(f"Subnet: {settings.subnet_cidr}")

    # Register with backend
    agent_id = register_with_backend()
    if not agent_id:
        logger.error("Failed to register with backend")
        sys.exit(1)

    # Start polling loops
    poller = AgentPoller(agent_id)
    poller.start()


if __name__ == "__main__":
    main()
