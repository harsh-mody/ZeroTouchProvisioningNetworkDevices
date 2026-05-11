from netmiko import ConnectHandler, NetmikoAuthenticationException, NetmikoTimeoutException
from typing import Optional, dict, list
import logging

logger = logging.getLogger(__name__)


class SSHExecutor:
    """SSH-based CLI command executor for network devices"""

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
    ):
        """Initialize SSH executor"""
        self.device_ip = device_ip
        self.username = username
        self.password = password
        self.private_key = private_key
        self.port = port
        self.device_type = self.DEVICE_TYPE_MAP.get(device_type, device_type)
        self.timeout = timeout
        self.connection = None

    async def connect(self) -> bool:
        """Establish SSH connection to device"""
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

            self.connection = ConnectHandler(**conn_params)
            logger.info(f"Connected to {self.device_ip}")
            return True

        except NetmikoAuthenticationException as e:
            logger.error(f"Authentication failed for {self.device_ip}: {str(e)}")
            return False
        except NetmikoTimeoutException as e:
            logger.error(f"Connection timeout for {self.device_ip}: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"Connection error for {self.device_ip}: {str(e)}")
            return False

    def parse_commands(self, rendered_config: str) -> list[str]:
        """Parse rendered config into individual CLI commands"""
        commands = []
        for line in rendered_config.split("\n"):
            line = line.strip()
            # Skip empty lines and comments
            if not line or line.startswith("#"):
                continue
            # Split by ! delimiter (common in Cisco IOS)
            if line == "!":
                continue
            commands.append(line)
        return commands

    async def execute_commands(
        self,
        commands: list[str],
        device_vendor: Optional[str] = None
    ) -> dict:
        """Execute list of commands on device"""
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
            # Cisco IOS: enter config mode
            if device_vendor and "cisco" in device_vendor.lower():
                self.connection.config_mode()
                results["output"] += "Entered configuration mode\n"

            # Execute commands
            for cmd in commands:
                try:
                    output = self.connection.send_command(cmd)
                    results["commands_executed"] += 1
                    results["output"] += f"\n# {cmd}\n{output}"
                except Exception as e:
                    results["commands_failed"] += 1
                    results["output"] += f"\n# {cmd}\nERROR: {str(e)}"
                    logger.warning(f"Command failed on {self.device_ip}: {cmd}")

            # Exit config mode for Cisco
            if device_vendor and "cisco" in device_vendor.lower():
                self.connection.exit_config_mode()
                results["output"] += "\nExited configuration mode\n"

            # Save config for supported devices
            if device_vendor:
                if "cisco" in device_vendor.lower():
                    try:
                        self.connection.send_command("write memory")
                        results["output"] += "\nConfiguration saved\n"
                    except Exception as e:
                        logger.warning(f"Failed to save config: {str(e)}")

            return results

        except Exception as e:
            results["success"] = False
            results["error"] = str(e)
            logger.error(f"Execution failed on {self.device_ip}: {str(e)}")
            return results

    async def verify_config(self, rendered_config: str) -> bool:
        """Verify config was applied correctly"""
        if not self.connection:
            return False

        try:
            # Get running config
            running_config = self.connection.send_command("show running-config")
            # Simple check: verify some key strings from config are present
            config_lines = rendered_config.split("\n")
            for line in config_lines[:5]:  # Check first 5 significant lines
                if line.strip() and not line.startswith("#"):
                    if line.strip() in running_config:
                        return True
            return False
        except Exception as e:
            logger.warning(f"Config verification failed: {str(e)}")
            return False

    async def disconnect(self):
        """Disconnect from device"""
        if self.connection:
            self.connection.disconnect()
            logger.info(f"Disconnected from {self.device_ip}")

    async def __aenter__(self):
        """Async context manager entry"""
        await self.connect()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.disconnect()
