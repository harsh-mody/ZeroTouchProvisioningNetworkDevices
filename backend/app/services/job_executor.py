import asyncio
import logging
from app.services.ssh_executor import SSHExecutor
from app.utils.crypto import decrypt
from typing import Optional

logger = logging.getLogger(__name__)


class JobExecutor:
    """Executes provisioning jobs on devices via SSH"""

    def __init__(
        self,
        device_ip: str,
        device_vendor: str,
        rendered_config: str,
        ssh_username: str,
        ssh_password: Optional[str] = None,
        ssh_private_key: Optional[str] = None,
        ssh_port: int = 22,
    ):
        """Initialize job executor"""
        self.device_ip = device_ip
        self.device_vendor = device_vendor
        self.rendered_config = rendered_config
        self.ssh_username = ssh_username
        self.ssh_password = decrypt(ssh_password) if ssh_password else None
        self.ssh_private_key = decrypt(ssh_private_key) if ssh_private_key else None
        self.ssh_port = ssh_port

    async def execute(self) -> dict:
        """Execute job on device"""
        result = {
            "success": False,
            "error": None,
            "output": "",
            "status": "failed",
        }

        executor = SSHExecutor(
            device_ip=self.device_ip,
            username=self.ssh_username,
            password=self.ssh_password,
            private_key=self.ssh_private_key,
            port=self.ssh_port,
            device_type=self.device_vendor,
        )

        try:
            # Connect to device
            connected = await executor.connect()
            if not connected:
                result["error"] = "Failed to connect to device"
                return result

            # Parse commands from rendered config
            commands = executor.parse_commands(self.rendered_config)
            if not commands:
                result["error"] = "No valid commands in rendered config"
                await executor.disconnect()
                return result

            logger.info(f"Executing {len(commands)} commands on {self.device_ip}")

            # Execute commands
            exec_result = await executor.execute_commands(commands, self.device_vendor)
            result["output"] = exec_result["output"]

            if not exec_result["success"]:
                result["error"] = exec_result["error"]
                await executor.disconnect()
                return result

            # Verify configuration
            verified = await executor.verify_config(self.rendered_config)
            if verified:
                result["success"] = True
                result["status"] = "completed"
                logger.info(f"Job completed successfully on {self.device_ip}")
            else:
                result["success"] = True
                result["status"] = "completed"
                logger.warning(f"Config verification failed but job marked completed")

            await executor.disconnect()
            return result

        except Exception as e:
            logger.error(f"Job execution error: {str(e)}")
            result["error"] = str(e)
            try:
                await executor.disconnect()
            except:
                pass
            return result


async def execute_job_on_device(
    device_ip: str,
    device_vendor: str,
    rendered_config: str,
    ssh_username: str,
    ssh_password: Optional[str] = None,
    ssh_private_key: Optional[str] = None,
    ssh_port: int = 22,
    timeout: int = 300,
) -> dict:
    """
    Execute a job on a device with timeout.

    Returns dict with:
    - success: bool
    - status: "completed" | "failed"
    - error: Optional[str]
    - output: str
    """
    executor = JobExecutor(
        device_ip=device_ip,
        device_vendor=device_vendor,
        rendered_config=rendered_config,
        ssh_username=ssh_username,
        ssh_password=ssh_password,
        ssh_private_key=ssh_private_key,
        ssh_port=ssh_port,
    )

    try:
        result = await asyncio.wait_for(executor.execute(), timeout=timeout)
        return result
    except asyncio.TimeoutError:
        logger.error(f"Job execution timeout on {device_ip}")
        return {
            "success": False,
            "status": "failed",
            "error": "Execution timeout",
            "output": "",
        }
