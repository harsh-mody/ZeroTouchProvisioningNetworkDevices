import logging
from netmiko import ConnectHandler, NetmikoAuthenticationException, NetmikoTimeoutException
from ztp_agent.executor.base import DeviceExecutor

logger = logging.getLogger(__name__)


class CiscoIOSExecutor(DeviceExecutor):
    """Executor for Cisco IOS devices"""

    def connect(self) -> bool:
        """Connect to Cisco IOS device"""
        try:
            self.connection = ConnectHandler(
                device_type="cisco_ios",
                host=self.ip,
                username=self.username,
                password=self.password,
                port=self.port,
                timeout=10,
                session_log=None,
            )
            logger.info(f"Connected to Cisco IOS device {self.ip}")
            return True
        except NetmikoAuthenticationException:
            logger.error(f"Authentication failed for {self.ip}")
            return False
        except NetmikoTimeoutException:
            logger.error(f"Connection timeout for {self.ip}")
            return False
        except Exception as e:
            logger.error(f"Connection error for {self.ip}: {e}")
            return False

    def disconnect(self) -> None:
        """Disconnect from device"""
        if self.connection:
            self.connection.disconnect()

    def apply_config(self, config_text: str, log_callback=None) -> bool:
        """Apply configuration to Cisco IOS device"""
        if not self.connection:
            self._log("Not connected to device", "error", log_callback)
            return False

        try:
            # Split config into lines and send
            config_lines = config_text.strip().split("\n")
            config_lines = [line.strip() for line in config_lines if line.strip()]

            self._log(f"Sending {len(config_lines)} config lines", "info", log_callback)

            # Enter config mode and send commands
            output = self.connection.send_config_set(config_lines)
            self._log(f"Config applied successfully", "info", log_callback)

            # Save configuration
            self.connection.send_command("write memory")
            self._log("Configuration saved", "info", log_callback)

            return True

        except Exception as e:
            error_msg = f"Failed to apply config: {e}"
            self._log(error_msg, "error", log_callback)
            return False

    def verify_reachability(self) -> bool:
        """Verify device is reachable"""
        try:
            test = ConnectHandler(
                device_type="cisco_ios",
                host=self.ip,
                username=self.username,
                password=self.password,
                port=self.port,
                timeout=5,
            )
            test.disconnect()
            return True
        except:
            return False
