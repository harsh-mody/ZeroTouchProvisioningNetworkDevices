from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)


class DeviceExecutor(ABC):
    """Abstract base class for device executors"""

    def __init__(self, ip: str, username: str, password: str, port: int = 22):
        self.ip = ip
        self.username = username
        self.password = password
        self.port = port
        self.connection = None

    @abstractmethod
    def connect(self) -> bool:
        """Connect to device"""
        pass

    @abstractmethod
    def disconnect(self) -> None:
        """Disconnect from device"""
        pass

    @abstractmethod
    def apply_config(self, config_text: str, log_callback=None) -> bool:
        """Apply configuration to device"""
        pass

    @abstractmethod
    def verify_reachability(self) -> bool:
        """Check if device is reachable"""
        pass

    def _log(self, message: str, level: str = "info", log_callback=None):
        """Log message, optionally callback to backend"""
        getattr(logger, level)(message)
        if log_callback:
            log_callback(level, message)
