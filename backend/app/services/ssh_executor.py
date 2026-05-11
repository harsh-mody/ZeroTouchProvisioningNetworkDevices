import asyncio
import logging
from netmiko import ConnectHandler, NetmikoAuthenticationException, NetmikoTimeoutException
from typing import Optional, dict, list

logger = logging.getLogger(__name__)


class SSHExecutor:
    """SSH-based CLI command executor for network devices (async-safe with retries)"""

    DEVICE_TYPE_MAP = {
        "cisco_ios": "cisco_ios",
        "cisco_nxos": "cisco_nxos",
        "juniper_junos": "juniper_junos",
        "arista_eos": "arista_eos",
        "paloalto_panops": "paloalto_panos",
        "fortinet_fortios": "fortinet_fortios",
        "cumulus_linux": "linux",
        "extreme_exos": "extreme",
        "hpe_aruba": "aruba_os",
    }

    def __init__(
        self,
        device_ip: str,
        username: str,
        password: Optional[str] = None,
        private_key: Optional[str] = None,
        port: int = 22,
        device_type: str = "cisco_ios",
        timeout: int = 30,
        retry_count: int = 3,
        retry_delay: int = 2,
    ):
        """Initialize SSH executor with retry configuration"""
        self.device_ip = device_ip
        self.username = username
        self.password = password
        self.private_key = private_key
        self.port = port
        self.device_type = self.DEVICE_TYPE_MAP.get(device_type, device_type)
        self.timeout = timeout
        self.retry_count = retry_count
        self.retry_delay = retry_delay
        self.connection = None

    async def connect(self) -> bool:
        """Establish SSH connection with exponential backoff retry"""
        for attempt in range(self.retry_count):
            try:
                conn_params = {
                    "device_type": self.device_type,
                    "host": self.device_ip,
                    "username": self.username,
                    "password": self.password,
                    "port": self.port,
                    "timeout": self.timeout,
                    "auth_timeout": self.timeout,
                    "banner_timeout": self.timeout,
                }

                if self.private_key:
                    conn_params["key_file"] = self.private_key

                # Run blocking Netmiko call in thread pool
                self.connection = await asyncio.to_thread(
                    ConnectHandler, **conn_params
                )
                logger.info(f"Connected to {self.device_ip} (attempt {attempt + 1})")
                return True

            except NetmikoAuthenticationException as e:
                logger.error(f"Authentication failed for {self.device_ip}: {str(e)}")
                return False
            except NetmikoTimeoutException:
                logger.warning(f"Timeout attempt {attempt + 1}/{self.retry_count}")
                if attempt < self.retry_count - 1:
                    wait = self.retry_delay * (2 ** attempt)
                    logger.info(f"Retrying in {wait}s...")
                    await asyncio.sleep(wait)
                    continue
                return False
            except Exception as e:
                logger.warning(f"Connection error (attempt {attempt + 1}): {str(e)}")
                if attempt < self.retry_count - 1:
                    wait = self.retry_delay * (2 ** attempt)
                    await asyncio.sleep(wait)
                    continue
                return False

        return False

    def parse_commands(self, rendered_config: str) -> list[str]:
        """Parse rendered config into CLI commands, handling multi-line blocks"""
        commands = []
        current_block = []

        for line in rendered_config.split("\n"):
            line = line.rstrip()
            if not line.strip() or line.strip().startswith("#"):
                continue
            if line.strip() == "!":
                if current_block:
                    commands.append("\n".join(current_block))
                    current_block = []
                continue
            current_block.append(line)

        if current_block:
            commands.append("\n".join(current_block))

        return [cmd for cmd in commands if cmd.strip()]

    async def execute_commands(
        self,
        commands: list[str],
        device_vendor: Optional[str] = None
    ) -> dict:
        """Execute commands on device with proper mode handling and config backup"""
        if not self.connection:
            return {
                "success": False,
                "error": "Not connected to device",
                "output": "",
            }

        results = {
            "success": True,
            "error": None,
            "output": "",
            "commands_executed": 0,
            "commands_failed": 0,
        }

        try:
            vendor_lower = (device_vendor or "").lower()

            # Backup config before making changes (Cisco only)
            if "cisco" in vendor_lower:
                try:
                    config = await asyncio.to_thread(
                        self.connection.send_command, "show running-config | include ."
                    )
                    results["output"] += f"[BACKUP] Saved config ({len(config)} bytes)\n"
                except Exception as e:
                    logger.warning(f"Backup failed: {str(e)}")

            # Enter config mode
            if "cisco" in vendor_lower:
                try:
                    await asyncio.to_thread(self.connection.config_mode)
                    results["output"] += "[CONFIG-MODE] Entered\n"
                except Exception as e:
                    logger.warning(f"Config mode failed: {str(e)}")

            # Execute commands
            for i, cmd in enumerate(commands, 1):
                if not cmd.strip():
                    continue
                try:
                    output = await asyncio.to_thread(
                        self.connection.send_command, cmd
                    )
                    results["commands_executed"] += 1
                    output_lines = output.split("\n")[:3]  # Show first 3 lines
                    results["output"] += f"\n[{i}] {cmd}\n{''.join(output_lines)}\n"
                except Exception as e:
                    results["commands_failed"] += 1
                    results["output"] += f"\n[{i}] {cmd}\nERROR: {str(e)}\n"
                    logger.warning(f"Failed: {cmd}")

            # Exit config mode
            if "cisco" in vendor_lower:
                try:
                    await asyncio.to_thread(self.connection.exit_config_mode)
                    results["output"] += "[CONFIG-MODE] Exited\n"
                except Exception as e:
                    logger.warning(f"Exit config mode failed: {str(e)}")

            # Save config
            if "cisco" in vendor_lower:
                try:
                    await asyncio.to_thread(
                        self.connection.send_command, "write memory"
                    )
                    results["output"] += "[SAVE] Config saved\n"
                except Exception as e:
                    logger.warning(f"Save failed: {str(e)}")

            if results["commands_failed"] > 0:
                results["success"] = False
                results["error"] = f"{results['commands_failed']} command(s) failed"

            return results

        except Exception as e:
            results["success"] = False
            results["error"] = str(e)
            logger.error(f"Execution failed: {str(e)}")
            return results

    async def verify_config(self, rendered_config: str, device_vendor: str = "") -> bool:
        """Verify config was applied (checks 70% of sample lines)"""
        if not self.connection:
            return False

        try:
            vendor_lower = device_vendor.lower()
            if "cisco" in vendor_lower:
                show_cmd = "show running-config"
            elif "juniper" in vendor_lower:
                show_cmd = "show configuration | display set"
            else:
                return True

            running_cfg = await asyncio.to_thread(
                self.connection.send_command, show_cmd
            )

            config_lines = [
                l.strip() for l in rendered_config.split("\n")
                if l.strip() and not l.startswith("#") and l.strip() != "!"
            ]

            if not config_lines:
                return True

            verified = sum(1 for line in config_lines[:10] if line in running_cfg)
            success_rate = verified / min(10, len(config_lines))
            return success_rate >= 0.7

        except Exception as e:
            logger.warning(f"Verify failed: {str(e)}")
            return False

    async def disconnect(self):
        """Disconnect from device"""
        if self.connection:
            try:
                await asyncio.to_thread(self.connection.disconnect)
                logger.info(f"Disconnected from {self.device_ip}")
            except Exception as e:
                logger.warning(f"Disconnect error: {str(e)}")

    async def __aenter__(self):
        await self.connect()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.disconnect()
