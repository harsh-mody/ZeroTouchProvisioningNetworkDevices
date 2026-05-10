import socket
import logging
from ztp_agent.discovery.snmp_scanner import DeviceCandidate
from ztp_agent.config import settings

logger = logging.getLogger(__name__)


class SSHFingerprintScanner:
    def __init__(self, port: int = None):
        self.port = port or settings.ssh_port
        self.timeout = 3

    def scan_ip(self, ip_address: str) -> DeviceCandidate | None:
        """Grab SSH banner from device to infer vendor"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            sock.connect((ip_address, self.port))

            # Receive SSH banner
            banner = sock.recv(1024).decode("utf-8", errors="ignore")
            sock.close()

            logger.debug(f"SSH banner from {ip_address}: {banner}")

            # Parse vendor from banner
            vendor = self._parse_vendor_from_banner(banner)
            hostname = self._parse_hostname_from_banner(banner)

            return DeviceCandidate(
                ip_address=ip_address,
                vendor=vendor,
                hostname=hostname,
            )

        except socket.timeout:
            return None
        except ConnectionRefusedError:
            return None
        except Exception as e:
            logger.debug(f"SSH scan error on {ip_address}: {e}")
            return None

    def _parse_vendor_from_banner(self, banner: str) -> str:
        """Infer vendor from SSH banner"""
        banner_lower = banner.lower()
        if "cisco" in banner_lower:
            return "cisco"
        elif "fortinet" in banner_lower or "fortigate" in banner_lower:
            return "fortinet"
        elif "juniper" in banner_lower:
            return "juniper"
        return "unknown"

    def _parse_hostname_from_banner(self, banner: str) -> str | None:
        """Try to extract hostname from banner"""
        # Most banners start with "SSH-2.0-<product>_<version>"
        parts = banner.split("_")
        if len(parts) > 1:
            return parts[0].replace("SSH-2.0-", "").strip()
        return None
