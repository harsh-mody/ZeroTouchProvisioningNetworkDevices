import ipaddress
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from ztp_agent.discovery.snmp_scanner import SNMPScanner
from ztp_agent.discovery.ssh_fingerprint import SSHFingerprintScanner

logger = logging.getLogger(__name__)


class DiscoveryOrchestrator:
    def __init__(self):
        self.snmp_scanner = SNMPScanner()
        self.ssh_scanner = SSHFingerprintScanner()
        self.discovered_devices = {}  # ip_address -> device info

    def run(self, subnet_cidr: str) -> list[dict]:
        """Run full discovery pipeline"""
        logger.info(f"Starting discovery on {subnet_cidr}")

        # Phase 1: SNMP scan
        snmp_devices = self.snmp_scanner.scan_subnet(subnet_cidr)
        for device in snmp_devices:
            self.discovered_devices[device.ip_address] = device

        # Phase 2: SSH banner grab for non-responding IPs
        ssh_devices = self._scan_subnet_ssh(subnet_cidr)
        for device in ssh_devices:
            if device.ip_address not in self.discovered_devices:
                self.discovered_devices[device.ip_address] = device

        # Phase 3: Deduplicate and return
        result = [
            device.to_dict()
            for device in self.discovered_devices.values()
            if device.vendor != "unknown"  # Filter out unknown vendors for now
        ]

        logger.info(f"Discovery complete: found {len(result)} devices")
        return result

    def _scan_subnet_ssh(self, subnet_cidr: str) -> list:
        """SSH scan subnet in parallel"""
        network = ipaddress.IPv4Network(subnet_cidr, strict=False)
        devices = []

        # Use thread pool for SSH scanning (I/O bound)
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = {
                executor.submit(self.ssh_scanner.scan_ip, str(ip)): ip
                for ip in list(network.hosts())[:50]  # Limit to first 50 IPs
            }

            for future in as_completed(futures):
                try:
                    device = future.result()
                    if device:
                        devices.append(device)
                except Exception as e:
                    logger.error(f"SSH scan error: {e}")

        return devices
