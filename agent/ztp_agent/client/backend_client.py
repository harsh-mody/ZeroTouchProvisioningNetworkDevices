import requests
from requests.auth import HTTPBearerAuth
from ztp_agent.config import settings
import logging

logger = logging.getLogger(__name__)


class BackendClient:
    def __init__(self, api_key: str = None):
        self.base_url = settings.backend_url.rstrip("/")
        self.api_key = api_key or settings.api_key
        self.session = requests.Session()
        self.session.headers.update(
            {"X-Agent-API-Key": self.api_key}
        )
        self.session.verify = settings.ssl_verify

    def register(self, agent_name: str, api_key: str) -> dict:
        """Register agent with backend"""
        response = self.session.post(
            f"{self.base_url}/api/v1/agent/register",
            json={"name": agent_name, "api_key": api_key},
        )
        response.raise_for_status()
        return response.json()

    def heartbeat(self) -> dict:
        """Send heartbeat"""
        response = self.session.post(
            f"{self.base_url}/api/v1/agent/heartbeat"
        )
        response.raise_for_status()
        return response.json()

    def sync_devices(self, devices: list[dict]) -> dict:
        """Sync discovered devices"""
        response = self.session.post(
            f"{self.base_url}/api/v1/agent/devices/sync",
            json=devices,
        )
        response.raise_for_status()
        return response.json()

    def get_pending_jobs(self) -> dict:
        """Get pending jobs"""
        response = self.session.get(
            f"{self.base_url}/api/v1/agent/jobs/pending"
        )
        response.raise_for_status()
        return response.json()

    def start_job(self, job_id: str) -> dict:
        """Mark job as started, receive rendered config"""
        response = self.session.post(
            f"{self.base_url}/api/v1/agent/jobs/{job_id}/start"
        )
        response.raise_for_status()
        return response.json()

    def complete_job(self, job_id: str, status: str, error_message: str = None) -> dict:
        """Report job completion"""
        data = {"status": status}
        if error_message:
            data["error_message"] = error_message

        response = self.session.post(
            f"{self.base_url}/api/v1/agent/jobs/{job_id}/complete",
            json=data,
        )
        response.raise_for_status()
        return response.json()

    def append_logs(self, job_id: str, logs: list[dict]) -> dict:
        """Append log lines to job"""
        response = self.session.post(
            f"{self.base_url}/api/v1/agent/jobs/{job_id}/logs",
            json=logs,
        )
        response.raise_for_status()
        return response.json()
