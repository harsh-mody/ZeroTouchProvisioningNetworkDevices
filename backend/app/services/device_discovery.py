import asyncio
import logging
from typing import Optional, dict, list
from ipaddress import IPv4Network

logger = logging.getLogger(__name__)


class DeviceDiscovery:
    """Discover network devices via SNMP or ARP scan"""

    VENDOR_SYSID_MAP = {
        "1.3.6.1.4.1.9": "cisco_ios",           # Cisco
        "1.3.6.1.4.1.74": "juniper_junos",       # Juniper
        "1.3.6.1.4.1.25053": "arista_eos",       # Arista
        "1.3.6.1.4.1.8072": "cumulus_linux",     # Net-SNMP
        "1.3.6.1.4.1.2636": "juniper_junos",     # Juniper Products
    }

    def __init__(self, subnet: str, community: str = "public", timeout: int = 2):
        """Initialize device discovery"""
        self.subnet = subnet
        self.community = community
        self.timeout = timeout

    async def scan_subnet(self) -> list[dict]:
        """
        Scan subnet for devices.
        Returns list of discovered device info.
        """
        try:
            from pysnmp.hlapi import *
            from ipaddress import IPv4Network
        except ImportError:
            logger.warning("pysnmp not installed, skipping SNMP discovery")
            return []

        devices = []
        try:
            network = IPv4Network(self.subnet, strict=False)
        except Exception as e:
            logger.error(f"Invalid subnet: {str(e)}")
            return []

        # Scan each IP in subnet (limit to reasonable size)
        host_count = network.num_addresses
        if host_count > 254:
            logger.warning(f"Subnet too large ({host_count} hosts), limiting scan")
            # Only scan .1 to .254 range
            hosts = [str(network.network_address + i) for i in range(1, min(254, host_count))]
        else:
            hosts = [str(ip) for ip in network.hosts()]

        for ip in hosts:
            device_info = await self._probe_device(ip)
            if device_info:
                devices.append(device_info)

        return devices

    async def _probe_device(self, ip: str) -> Optional[dict]:
        """Probe single IP for device info"""
        try:
            # Try SNMP first
            device = await self._snmp_probe(ip)
            if device:
                return device

            # Fallback: SSH banner probe
            device = await self._ssh_probe(ip)
            return device

        except Exception as e:
            logger.debug(f"Probe {ip} failed: {str(e)}")
            return None

    async def _snmp_probe(self, ip: str) -> Optional[dict]:
        """Probe device via SNMP"""
        try:
            from pysnmp.hlapi import getCmd, SnmpEngine, CommunityData, UdpTransportTarget, ContextData, ObjectType, ObjectIdentity
            import asyncio
        except ImportError:
            return None

        try:
            engine = SnmpEngine()

            # Get sysDescr and sysObjectID
            error_indication, error_status, error_index, var_binds = await asyncio.to_thread(
                lambda: next(
                    getCmd(
                        engine,
                        CommunityData(self.community),
                        UdpTransportTarget((ip, 161), timeout=self.timeout),
                        ContextData(),
                        ObjectType(ObjectIdentity("1.3.6.1.2.1.1.1.0")),  # sysDescr
                        ObjectType(ObjectIdentity("1.3.6.1.2.1.1.2.0")),  # sysObjectID
                    )
                )
            )

            if error_indication:
                return None

            sys_descr = ""
            sys_oid = ""

            for name, val in var_binds:
                if "1.1.0" in str(name):
                    sys_descr = str(val)
                elif "1.2.0" in str(name):
                    sys_oid = str(val)

            # Detect vendor
            vendor = self._detect_vendor(sys_descr, sys_oid)

            return {
                "ip_address": ip,
                "hostname": ip,
                "vendor": vendor,
                "status": "discovered",
                "os_version": sys_descr[:100],
            }

        except Exception as e:
            logger.debug(f"SNMP probe {ip} failed: {str(e)}")
            return None

    async def _ssh_probe(self, ip: str) -> Optional[dict]:
        """Probe device via SSH banner"""
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(ip, 22),
                timeout=self.timeout
            )
            banner = await asyncio.wait_for(reader.readline(), timeout=1)
            writer.close()

            banner_str = banner.decode().strip()
            vendor = self._detect_vendor(banner_str, "")

            return {
                "ip_address": ip,
                "hostname": ip,
                "vendor": vendor or "unknown",
                "status": "discovered",
            }

        except Exception:
            return None

    def _detect_vendor(self, sys_descr: str, sys_oid: str) -> str:
        """Detect vendor from system description and OID"""
        sys_descr_lower = sys_descr.lower()

        # Check OID map
        for oid_prefix, vendor in self.VENDOR_SYSID_MAP.items():
            if oid_prefix in sys_oid:
                return vendor

        # Check description keywords
        if "cisco" in sys_descr_lower:
            return "cisco_ios"
        elif "juniper" in sys_descr_lower:
            return "juniper_junos"
        elif "arista" in sys_descr_lower:
            return "arista_eos"
        elif "palo alto" in sys_descr_lower or "panos" in sys_descr_lower:
            return "paloalto_panops"
        elif "fortinet" in sys_descr_lower or "fortigate" in sys_descr_lower:
            return "fortinet_fortios"
        elif "extreme" in sys_descr_lower or "exos" in sys_descr_lower:
            return "extreme_exos"
        elif "cumulus" in sys_descr_lower:
            return "cumulus_linux"

        return "unknown"


async def discover_devices_in_subnet(subnet: str) -> list[dict]:
    """Helper function to discover devices in a subnet"""
    discovery = DeviceDiscovery(subnet)
    return await discovery.scan_subnet()
