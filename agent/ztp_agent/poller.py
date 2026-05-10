import time
import logging
import traceback
from threading import Thread
from ztp_agent.client.backend_client import BackendClient
from ztp_agent.config import settings
from ztp_agent.discovery.orchestrator import DiscoveryOrchestrator
from ztp_agent.executor.cisco_ios import CiscoIOSExecutor
from ztp_agent.executor.fortinet import FortinetExecutor

logger = logging.getLogger(__name__)


class AgentPoller:
    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self.client = BackendClient()
        self.discovery = DiscoveryOrchestrator()
        self.running = True

    def start(self):
        """Start all polling loops"""
        threads = [
            Thread(target=self.heartbeat_loop, daemon=True),
            Thread(target=self.discovery_loop, daemon=True),
            Thread(target=self.poll_loop, daemon=True),
        ]

        for thread in threads:
            thread.start()

        logger.info("Agent polling loops started")

        # Keep main thread alive
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("Agent shutting down")
            self.running = False

    def heartbeat_loop(self):
        """Send heartbeat every N seconds"""
        while self.running:
            try:
                self.client.heartbeat()
                logger.debug("Heartbeat sent")
            except Exception as e:
                logger.warning(f"Heartbeat failed: {e}")

            time.sleep(settings.heartbeat_interval)

    def discovery_loop(self):
        """Run device discovery every N seconds"""
        while self.running:
            try:
                devices = self.discovery.run(settings.subnet_cidr)
                if devices:
                    self.client.sync_devices(devices)
                    logger.info(f"Synced {len(devices)} devices")
            except Exception as e:
                logger.error(f"Discovery failed: {e}")

            time.sleep(settings.discovery_interval)

    def poll_loop(self):
        """Poll for and execute pending jobs"""
        while self.running:
            try:
                response = self.client.get_pending_jobs()
                jobs = response.get("jobs", [])

                for job in jobs:
                    self._execute_job(job)

            except Exception as e:
                logger.error(f"Job polling failed: {e}")

            time.sleep(settings.poll_interval)

    def _execute_job(self, job: dict):
        """Execute a single provisioning job"""
        job_id = job.get("id")
        device_id = job.get("device_id")
        vendor = job.get("vendor", "unknown")  # Would come from device lookup

        logger.info(f"Executing job {job_id}")

        # Collect logs to send back
        logs = []

        def log_callback(level: str, message: str):
            logs.append({"level": level, "message": message})

        try:
            # Start job and get rendered config
            start_response = self.client.start_job(job_id)
            rendered_config = start_response.get("rendered_config")

            if not rendered_config:
                raise ValueError("No rendered config received")

            # Get executor based on vendor
            executor = self._get_executor(vendor, device_id, log_callback)
            if not executor:
                raise ValueError(f"No executor for vendor: {vendor}")

            # Connect to device
            if not executor.connect():
                raise Exception("Failed to connect to device")

            # Apply configuration
            if not executor.apply_config(rendered_config, log_callback):
                raise Exception("Failed to apply configuration")

            executor.disconnect()

            # Report success
            self.client.complete_job(job_id, "success")
            log_callback("info", "Job completed successfully")

        except Exception as e:
            error_msg = f"Job failed: {str(e)}\n{traceback.format_exc()}"
            log_callback("error", error_msg)
            logger.error(error_msg)

            try:
                self.client.complete_job(job_id, "failed", error_msg)
            except Exception as e2:
                logger.error(f"Failed to report job failure: {e2}")

        finally:
            # Send all logs
            if logs:
                try:
                    self.client.append_logs(job_id, logs)
                except Exception as e:
                    logger.error(f"Failed to send logs: {e}")

    def _get_executor(self, vendor: str, device_id: str, log_callback):
        """Get appropriate executor for device vendor"""
        # Would fetch device credentials from backend in real implementation
        username = settings.ssh_username
        password = settings.ssh_password
        # ip would come from device lookup

        if vendor == "cisco":
            return CiscoIOSExecutor("0.0.0.0", username, password)
        elif vendor == "fortinet":
            return FortinetExecutor("0.0.0.0", username, password)
        else:
            return None
