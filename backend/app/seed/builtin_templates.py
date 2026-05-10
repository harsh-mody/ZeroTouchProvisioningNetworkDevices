import json

BUILTIN_TEMPLATES = [
    {
        "slug": "management_setup",
        "vendor": "cisco_ios",
        "name": "Cisco IOS Management Setup",
        "description": "Configure management interface, SSH, SNMP, and NTP on Cisco IOS",
        "template_file": "cisco_ios/management_setup.j2",
        "parameters_schema": {
            "type": "object",
            "required": [
                "mgmt_interface",
                "mgmt_ip",
                "mgmt_mask",
                "ntp_server",
                "snmp_community",
                "ssh_domain",
            ],
            "properties": {
                "mgmt_interface": {
                    "type": "string",
                    "title": "Management Interface",
                    "example": "GigabitEthernet0/0",
                },
                "mgmt_ip": {
                    "type": "string",
                    "format": "ipv4",
                    "title": "Management IP",
                },
                "mgmt_mask": {
                    "type": "string",
                    "title": "Subnet Mask",
                    "example": "255.255.255.0",
                },
                "ntp_server": {
                    "type": "string",
                    "title": "NTP Server IP/Hostname",
                },
                "snmp_community": {
                    "type": "string",
                    "title": "SNMP Read Community",
                },
                "snmp_location": {
                    "type": "string",
                    "title": "SNMP Location",
                    "default": "Unknown",
                },
                "snmp_contact": {
                    "type": "string",
                    "title": "SNMP Contact",
                    "default": "noc@example.com",
                },
                "ssh_domain": {
                    "type": "string",
                    "title": "SSH Domain Name",
                },
                "ssh_key_bits": {
                    "type": "integer",
                    "title": "RSA Key Size",
                    "default": 2048,
                    "enum": [1024, 2048, 4096],
                },
            },
        },
    },
    {
        "slug": "bgp_setup",
        "vendor": "cisco_ios",
        "name": "Cisco IOS BGP Setup",
        "description": "Configure BGP routing on Cisco IOS",
        "template_file": "cisco_ios/bgp_setup.j2",
        "parameters_schema": {
            "type": "object",
            "required": [
                "local_as",
                "router_id",
                "peer_ip",
                "peer_as",
                "advertised_networks",
            ],
            "properties": {
                "local_as": {
                    "type": "integer",
                    "title": "Local AS Number",
                },
                "router_id": {
                    "type": "string",
                    "format": "ipv4",
                    "title": "BGP Router ID",
                },
                "peer_ip": {
                    "type": "string",
                    "format": "ipv4",
                    "title": "Peer IP Address",
                },
                "peer_as": {
                    "type": "integer",
                    "title": "Peer AS Number",
                },
                "peer_description": {
                    "type": "string",
                    "title": "Peer Description",
                    "default": "ZTP-Peer",
                },
                "advertised_networks": {
                    "type": "array",
                    "title": "Advertised Networks",
                    "items": {
                        "type": "object",
                        "required": ["prefix", "mask"],
                        "properties": {
                            "prefix": {
                                "type": "string",
                                "format": "ipv4",
                            },
                            "mask": {
                                "type": "string",
                            },
                        },
                    },
                },
            },
        },
    },
    {
        "slug": "management_setup",
        "vendor": "fortinet_fortios",
        "name": "Fortinet FortiOS Management Setup",
        "description": "Configure management interface, SNMP, and NTP on Fortinet FortiOS",
        "template_file": "fortinet_fortios/management_setup.j2",
        "parameters_schema": {
            "type": "object",
            "required": [
                "mgmt_interface",
                "mgmt_ip",
                "mgmt_mask",
                "ntp_server",
                "snmp_community",
            ],
            "properties": {
                "mgmt_interface": {
                    "type": "string",
                    "title": "Management Interface",
                    "example": "port1",
                },
                "mgmt_ip": {
                    "type": "string",
                    "format": "ipv4",
                    "title": "Management IP",
                },
                "mgmt_mask": {
                    "type": "string",
                    "title": "Subnet Mask",
                    "example": "255.255.255.0",
                },
                "ntp_server": {
                    "type": "string",
                    "title": "NTP Server IP/Hostname",
                },
                "snmp_community": {
                    "type": "string",
                    "title": "SNMP Community",
                },
                "snmp_location": {
                    "type": "string",
                    "title": "SNMP Location",
                    "default": "Unknown",
                },
                "snmp_contact": {
                    "type": "string",
                    "title": "SNMP Contact",
                    "default": "noc@example.com",
                },
            },
        },
    },
    {
        "slug": "bgp_setup",
        "vendor": "fortinet_fortios",
        "name": "Fortinet FortiOS BGP Setup",
        "description": "Configure BGP routing on Fortinet FortiOS",
        "template_file": "fortinet_fortios/bgp_setup.j2",
        "parameters_schema": {
            "type": "object",
            "required": [
                "local_as",
                "router_id",
                "peer_ip",
                "peer_as",
                "advertised_networks",
            ],
            "properties": {
                "local_as": {
                    "type": "integer",
                    "title": "Local AS Number",
                },
                "router_id": {
                    "type": "string",
                    "format": "ipv4",
                    "title": "BGP Router ID",
                },
                "peer_ip": {
                    "type": "string",
                    "format": "ipv4",
                    "title": "Peer IP Address",
                },
                "peer_as": {
                    "type": "integer",
                    "title": "Peer AS Number",
                },
                "peer_description": {
                    "type": "string",
                    "title": "Peer Description",
                    "default": "ZTP-Peer",
                },
                "advertised_networks": {
                    "type": "array",
                    "title": "Advertised Networks",
                    "items": {
                        "type": "object",
                        "required": ["prefix", "mask"],
                        "properties": {
                            "prefix": {
                                "type": "string",
                                "format": "ipv4",
                            },
                            "mask": {
                                "type": "string",
                            },
                        },
                    },
                },
            },
        },
    },
    {
        "slug": "ospf_setup",
        "vendor": "cisco_ios",
        "name": "Cisco IOS OSPF Routing Setup",
        "description": "Configure OSPF routing protocol on Cisco IOS",
        "template_file": "cisco_ios/ospf_setup.j2",
        "parameters_schema": {
            "type": "object",
            "required": [
                "process_id",
                "router_id",
                "networks",
                "area",
            ],
            "properties": {
                "process_id": {
                    "type": "integer",
                    "title": "OSPF Process ID",
                    "example": 1,
                },
                "router_id": {
                    "type": "string",
                    "format": "ipv4",
                    "title": "OSPF Router ID",
                },
                "networks": {
                    "type": "array",
                    "title": "Networks",
                    "items": {
                        "type": "object",
                        "required": ["prefix", "mask"],
                        "properties": {
                            "prefix": {
                                "type": "string",
                                "format": "ipv4",
                            },
                            "mask": {
                                "type": "string",
                            },
                        },
                    },
                },
                "area": {
                    "type": "integer",
                    "title": "OSPF Area",
                    "example": 0,
                },
                "passive_interfaces": {
                    "type": "array",
                    "title": "Passive Interfaces",
                    "items": {
                        "type": "string",
                    },
                    "default": [],
                },
            },
        },
    },
    {
        "slug": "vlan_setup",
        "vendor": "cisco_ios",
        "name": "Cisco IOS VLAN & Inter-VLAN Routing",
        "description": "Configure VLANs and inter-VLAN routing on Cisco IOS",
        "template_file": "cisco_ios/vlan_setup.j2",
        "parameters_schema": {
            "type": "object",
            "required": [
                "vlans",
                "trunk_interface",
            ],
            "properties": {
                "vlans": {
                    "type": "array",
                    "title": "VLANs",
                    "items": {
                        "type": "object",
                        "required": ["id", "name", "ip", "mask"],
                        "properties": {
                            "id": {
                                "type": "integer",
                            },
                            "name": {
                                "type": "string",
                            },
                            "ip": {
                                "type": "string",
                                "format": "ipv4",
                            },
                            "mask": {
                                "type": "string",
                            },
                        },
                    },
                },
                "trunk_interface": {
                    "type": "string",
                    "title": "Trunk Interface",
                    "example": "GigabitEthernet0/0/1",
                },
            },
        },
    },
    {
        "slug": "static_routes",
        "vendor": "cisco_ios",
        "name": "Cisco IOS Static Route Configuration",
        "description": "Configure static routes on Cisco IOS",
        "template_file": "cisco_ios/static_routes.j2",
        "parameters_schema": {
            "type": "object",
            "required": [
                "routes",
                "default_gateway",
            ],
            "properties": {
                "routes": {
                    "type": "array",
                    "title": "Static Routes",
                    "items": {
                        "type": "object",
                        "required": ["prefix", "mask", "next_hop"],
                        "properties": {
                            "prefix": {
                                "type": "string",
                                "format": "ipv4",
                            },
                            "mask": {
                                "type": "string",
                            },
                            "next_hop": {
                                "type": "string",
                                "format": "ipv4",
                            },
                        },
                    },
                },
                "default_gateway": {
                    "type": "string",
                    "format": "ipv4",
                    "title": "Default Gateway",
                },
            },
        },
    },
    {
        "slug": "acl_setup",
        "vendor": "cisco_ios",
        "name": "Cisco IOS Access Control List",
        "description": "Configure Access Control Lists on Cisco IOS",
        "template_file": "cisco_ios/acl_setup.j2",
        "parameters_schema": {
            "type": "object",
            "required": [
                "acl_name",
                "acl_type",
                "rules",
            ],
            "properties": {
                "acl_name": {
                    "type": "string",
                    "title": "ACL Name",
                },
                "acl_type": {
                    "type": "string",
                    "title": "ACL Type",
                    "enum": ["standard", "extended"],
                },
                "rules": {
                    "type": "array",
                    "title": "ACL Rules",
                    "items": {
                        "type": "object",
                        "required": ["action", "source"],
                        "properties": {
                            "action": {
                                "type": "string",
                                "enum": ["permit", "deny"],
                            },
                            "protocol": {
                                "type": "string",
                                "default": "ip",
                            },
                            "source": {
                                "type": "string",
                            },
                            "destination": {
                                "type": "string",
                                "default": "any",
                            },
                        },
                    },
                },
            },
        },
    },
    {
        "slug": "dhcp_server",
        "vendor": "cisco_ios",
        "name": "Cisco IOS DHCP Server Setup",
        "description": "Configure DHCP server on Cisco IOS",
        "template_file": "cisco_ios/dhcp_server.j2",
        "parameters_schema": {
            "type": "object",
            "required": [
                "pools",
            ],
            "properties": {
                "pools": {
                    "type": "array",
                    "title": "DHCP Pools",
                    "items": {
                        "type": "object",
                        "required": ["name", "network", "mask", "gateway", "dns"],
                        "properties": {
                            "name": {
                                "type": "string",
                            },
                            "network": {
                                "type": "string",
                                "format": "ipv4",
                            },
                            "mask": {
                                "type": "string",
                            },
                            "gateway": {
                                "type": "string",
                                "format": "ipv4",
                            },
                            "dns": {
                                "type": "array",
                                "items": {
                                    "type": "string",
                                    "format": "ipv4",
                                },
                            },
                        },
                    },
                },
                "excluded_ips": {
                    "type": "array",
                    "title": "Excluded IP Addresses",
                    "items": {
                        "type": "string",
                        "format": "ipv4",
                    },
                    "default": [],
                },
            },
        },
    },
    {
        "slug": "ospf_setup",
        "vendor": "fortinet_fortios",
        "name": "Fortinet FortiOS OSPF Routing Setup",
        "description": "Configure OSPF routing protocol on Fortinet FortiOS",
        "template_file": "fortinet_fortios/ospf_setup.j2",
        "parameters_schema": {
            "type": "object",
            "required": [
                "router_id",
                "networks",
                "area_id",
            ],
            "properties": {
                "router_id": {
                    "type": "string",
                    "format": "ipv4",
                    "title": "OSPF Router ID",
                },
                "networks": {
                    "type": "array",
                    "title": "Networks",
                    "items": {
                        "type": "object",
                        "required": ["prefix", "mask"],
                        "properties": {
                            "prefix": {
                                "type": "string",
                                "format": "ipv4",
                            },
                            "mask": {
                                "type": "string",
                            },
                        },
                    },
                },
                "area_id": {
                    "type": "string",
                    "title": "OSPF Area ID",
                    "example": "0.0.0.0",
                },
            },
        },
    },
    {
        "slug": "static_routes",
        "vendor": "fortinet_fortios",
        "name": "Fortinet FortiOS Static Route Configuration",
        "description": "Configure static routes on Fortinet FortiOS",
        "template_file": "fortinet_fortios/static_routes.j2",
        "parameters_schema": {
            "type": "object",
            "required": [
                "routes",
            ],
            "properties": {
                "routes": {
                    "type": "array",
                    "title": "Static Routes",
                    "items": {
                        "type": "object",
                        "required": ["prefix", "mask", "gateway", "interface"],
                        "properties": {
                            "prefix": {
                                "type": "string",
                                "format": "ipv4",
                            },
                            "mask": {
                                "type": "string",
                            },
                            "gateway": {
                                "type": "string",
                                "format": "ipv4",
                            },
                            "interface": {
                                "type": "string",
                            },
                            "distance": {
                                "type": "integer",
                                "default": 10,
                            },
                        },
                    },
                },
            },
        },
    },
    {
        "slug": "firewall_policy",
        "vendor": "fortinet_fortios",
        "name": "Fortinet FortiOS Firewall Policy Rules",
        "description": "Configure firewall policy rules on Fortinet FortiOS",
        "template_file": "fortinet_fortios/firewall_policy.j2",
        "parameters_schema": {
            "type": "object",
            "required": [
                "policies",
            ],
            "properties": {
                "policies": {
                    "type": "array",
                    "title": "Firewall Policies",
                    "items": {
                        "type": "object",
                        "required": ["name", "srcintf", "dstintf", "srcaddr", "dstaddr", "action", "service"],
                        "properties": {
                            "name": {
                                "type": "string",
                            },
                            "srcintf": {
                                "type": "string",
                            },
                            "dstintf": {
                                "type": "string",
                            },
                            "srcaddr": {
                                "type": "string",
                            },
                            "dstaddr": {
                                "type": "string",
                            },
                            "action": {
                                "type": "string",
                                "enum": ["accept", "deny"],
                            },
                            "service": {
                                "type": "array",
                                "items": {
                                    "type": "string",
                                },
                            },
                        },
                    },
                },
            },
        },
    },
    {
        "slug": "vlan_setup",
        "vendor": "fortinet_fortios",
        "name": "Fortinet FortiOS VLAN Interface Setup",
        "description": "Configure VLAN interfaces on Fortinet FortiOS",
        "template_file": "fortinet_fortios/vlan_setup.j2",
        "parameters_schema": {
            "type": "object",
            "required": [
                "vlans",
            ],
            "properties": {
                "vlans": {
                    "type": "array",
                    "title": "VLAN Interfaces",
                    "items": {
                        "type": "object",
                        "required": ["id", "interface", "ip", "mask", "alias"],
                        "properties": {
                            "id": {
                                "type": "integer",
                            },
                            "interface": {
                                "type": "string",
                            },
                            "ip": {
                                "type": "string",
                                "format": "ipv4",
                            },
                            "mask": {
                                "type": "string",
                            },
                            "alias": {
                                "type": "string",
                            },
                        },
                    },
                },
            },
        },
    },
    {
        "slug": "ipsec_vpn",
        "vendor": "fortinet_fortios",
        "name": "Fortinet FortiOS IPSec Site-to-Site VPN",
        "description": "Configure IPSec VPN on Fortinet FortiOS",
        "template_file": "fortinet_fortios/ipsec_vpn.j2",
        "parameters_schema": {
            "type": "object",
            "required": [
                "vpn_name",
                "remote_gw",
                "local_subnet",
                "remote_subnet",
                "psk",
                "ike_version",
            ],
            "properties": {
                "vpn_name": {
                    "type": "string",
                    "title": "VPN Name",
                },
                "remote_gw": {
                    "type": "string",
                    "format": "ipv4",
                    "title": "Remote Gateway IP",
                },
                "local_subnet": {
                    "type": "string",
                    "title": "Local Subnet",
                    "example": "192.168.1.0/24",
                },
                "remote_subnet": {
                    "type": "string",
                    "title": "Remote Subnet",
                    "example": "192.168.2.0/24",
                },
                "psk": {
                    "type": "string",
                    "title": "Pre-Shared Key",
                },
                "ike_version": {
                    "type": "integer",
                    "title": "IKE Version",
                    "enum": [1, 2],
                },
            },
        },
    },
    {
        "slug": "ospf_setup",
        "vendor": "juniper_junos",
        "name": "Juniper JunOS OSPF Routing Setup",
        "description": "Configure OSPF routing protocol on Juniper JunOS",
        "template_file": "juniper_junos/ospf_setup.j2",
        "parameters_schema": {
            "type": "object",
            "required": [
                "router_id",
                "area",
                "networks",
            ],
            "properties": {
                "router_id": {
                    "type": "string",
                    "format": "ipv4",
                    "title": "OSPF Router ID",
                },
                "area": {
                    "type": "string",
                    "title": "OSPF Area",
                    "example": "0.0.0.0",
                },
                "networks": {
                    "type": "array",
                    "title": "Networks",
                    "items": {
                        "type": "object",
                        "required": ["interface", "metric"],
                        "properties": {
                            "interface": {
                                "type": "string",
                            },
                            "metric": {
                                "type": "integer",
                                "default": 100,
                            },
                        },
                    },
                },
            },
        },
    },
    {
        "slug": "bgp_setup",
        "vendor": "juniper_junos",
        "name": "Juniper JunOS BGP Routing Setup",
        "description": "Configure BGP routing protocol on Juniper JunOS",
        "template_file": "juniper_junos/bgp_setup.j2",
        "parameters_schema": {
            "type": "object",
            "required": [
                "local_as",
                "router_id",
                "neighbors",
                "advertised_networks",
            ],
            "properties": {
                "local_as": {
                    "type": "integer",
                    "title": "Local AS Number",
                },
                "router_id": {
                    "type": "string",
                    "format": "ipv4",
                    "title": "BGP Router ID",
                },
                "neighbors": {
                    "type": "array",
                    "title": "BGP Neighbors",
                    "items": {
                        "type": "object",
                        "required": ["ip", "as"],
                        "properties": {
                            "ip": {
                                "type": "string",
                                "format": "ipv4",
                            },
                            "as": {
                                "type": "integer",
                            },
                            "description": {
                                "type": "string",
                                "default": "ZTP-Peer",
                            },
                        },
                    },
                },
                "advertised_networks": {
                    "type": "array",
                    "title": "Advertised Networks",
                    "items": {
                        "type": "string",
                    },
                },
            },
        },
    },
    {
        "slug": "vlan_setup",
        "vendor": "juniper_junos",
        "name": "Juniper JunOS VLAN Setup",
        "description": "Configure VLANs on Juniper JunOS",
        "template_file": "juniper_junos/vlan_setup.j2",
        "parameters_schema": {
            "type": "object",
            "required": [
                "vlans",
            ],
            "properties": {
                "vlans": {
                    "type": "array",
                    "title": "VLANs",
                    "items": {
                        "type": "object",
                        "required": ["name", "id", "ip", "prefix_length"],
                        "properties": {
                            "name": {
                                "type": "string",
                            },
                            "id": {
                                "type": "integer",
                            },
                            "ip": {
                                "type": "string",
                                "format": "ipv4",
                            },
                            "prefix_length": {
                                "type": "integer",
                                "minimum": 1,
                                "maximum": 32,
                            },
                        },
                    },
                },
            },
        },
    },
    {
        "slug": "static_routes",
        "vendor": "juniper_junos",
        "name": "Juniper JunOS Static Route Configuration",
        "description": "Configure static routes on Juniper JunOS",
        "template_file": "juniper_junos/static_routes.j2",
        "parameters_schema": {
            "type": "object",
            "required": [
                "routes",
            ],
            "properties": {
                "routes": {
                    "type": "array",
                    "title": "Static Routes",
                    "items": {
                        "type": "object",
                        "required": ["prefix", "prefix_length", "next_hop"],
                        "properties": {
                            "prefix": {
                                "type": "string",
                                "format": "ipv4",
                            },
                            "prefix_length": {
                                "type": "integer",
                                "minimum": 1,
                                "maximum": 32,
                            },
                            "next_hop": {
                                "type": "string",
                                "format": "ipv4",
                            },
                            "metric": {
                                "type": "integer",
                                "default": 0,
                            },
                        },
                    },
                },
                "default_gateway": {
                    "type": "string",
                    "format": "ipv4",
                    "title": "Default Gateway",
                },
            },
        },
    },
    {
        "slug": "security_policy",
        "vendor": "juniper_junos",
        "name": "Juniper JunOS Security Policy Rules",
        "description": "Configure security policies on Juniper JunOS",
        "template_file": "juniper_junos/security_policy.j2",
        "parameters_schema": {
            "type": "object",
            "required": [
                "policies",
            ],
            "properties": {
                "policies": {
                    "type": "array",
                    "title": "Security Policies",
                    "items": {
                        "type": "object",
                        "required": ["name", "from_zone", "to_zone", "source_address", "destination_address", "application", "action"],
                        "properties": {
                            "name": {
                                "type": "string",
                            },
                            "from_zone": {
                                "type": "string",
                            },
                            "to_zone": {
                                "type": "string",
                            },
                            "source_address": {
                                "type": "string",
                            },
                            "destination_address": {
                                "type": "string",
                            },
                            "application": {
                                "type": "array",
                                "items": {
                                    "type": "string",
                                },
                            },
                            "action": {
                                "type": "string",
                                "enum": ["accept", "deny", "reject"],
                            },
                        },
                    },
                },
            },
        },
    },
    {
        "slug": "ospf_setup",
        "vendor": "paloalto_panops",
        "name": "Palo Alto OSPF Routing Setup",
        "description": "Configure OSPF routing protocol on Palo Alto",
        "template_file": "paloalto_panops/ospf_setup.j2",
        "parameters_schema": {
            "type": "object",
            "required": [
                "router_id",
                "area",
                "networks",
            ],
            "properties": {
                "router_id": {
                    "type": "string",
                    "format": "ipv4",
                    "title": "OSPF Router ID",
                },
                "area": {
                    "type": "string",
                    "title": "OSPF Area",
                    "example": "0.0.0.0",
                },
                "networks": {
                    "type": "array",
                    "title": "Networks",
                    "items": {
                        "type": "object",
                        "required": ["interface", "prefix", "prefix_length"],
                        "properties": {
                            "interface": {
                                "type": "string",
                            },
                            "prefix": {
                                "type": "string",
                                "format": "ipv4",
                            },
                            "prefix_length": {
                                "type": "integer",
                                "minimum": 1,
                                "maximum": 32,
                            },
                        },
                    },
                },
            },
        },
    },
    {
        "slug": "bgp_setup",
        "vendor": "paloalto_panops",
        "name": "Palo Alto BGP Routing Setup",
        "description": "Configure BGP routing protocol on Palo Alto",
        "template_file": "paloalto_panops/bgp_setup.j2",
        "parameters_schema": {
            "type": "object",
            "required": [
                "local_as",
                "router_id",
                "peers",
            ],
            "properties": {
                "local_as": {
                    "type": "integer",
                    "title": "Local AS Number",
                },
                "router_id": {
                    "type": "string",
                    "format": "ipv4",
                    "title": "BGP Router ID",
                },
                "peers": {
                    "type": "array",
                    "title": "BGP Peers",
                    "items": {
                        "type": "object",
                        "required": ["name", "interface", "ip", "as_number"],
                        "properties": {
                            "name": {
                                "type": "string",
                            },
                            "interface": {
                                "type": "string",
                            },
                            "ip": {
                                "type": "string",
                                "format": "ipv4",
                            },
                            "as_number": {
                                "type": "integer",
                            },
                        },
                    },
                },
            },
        },
    },
    {
        "slug": "static_routes",
        "vendor": "paloalto_panops",
        "name": "Palo Alto Static Route Configuration",
        "description": "Configure static routes on Palo Alto",
        "template_file": "paloalto_panops/static_routes.j2",
        "parameters_schema": {
            "type": "object",
            "required": [
                "routes",
            ],
            "properties": {
                "routes": {
                    "type": "array",
                    "title": "Static Routes",
                    "items": {
                        "type": "object",
                        "required": ["name", "prefix", "prefix_length", "next_hop"],
                        "properties": {
                            "name": {
                                "type": "string",
                            },
                            "prefix": {
                                "type": "string",
                                "format": "ipv4",
                            },
                            "prefix_length": {
                                "type": "integer",
                                "minimum": 1,
                                "maximum": 32,
                            },
                            "next_hop": {
                                "type": "string",
                                "format": "ipv4",
                            },
                            "metric": {
                                "type": "integer",
                                "default": 10,
                            },
                        },
                    },
                },
            },
        },
    },
    {
        "slug": "security_policy",
        "vendor": "paloalto_panops",
        "name": "Palo Alto Security Policy Rules",
        "description": "Configure security policies on Palo Alto",
        "template_file": "paloalto_panops/security_policy.j2",
        "parameters_schema": {
            "type": "object",
            "required": [
                "policies",
            ],
            "properties": {
                "policies": {
                    "type": "array",
                    "title": "Security Policies",
                    "items": {
                        "type": "object",
                        "required": ["name", "from_zone", "to_zone", "source", "destination", "service", "application", "action"],
                        "properties": {
                            "name": {
                                "type": "string",
                            },
                            "from_zone": {
                                "type": "string",
                            },
                            "to_zone": {
                                "type": "string",
                            },
                            "source": {
                                "type": "array",
                                "items": {
                                    "type": "string",
                                },
                            },
                            "destination": {
                                "type": "array",
                                "items": {
                                    "type": "string",
                                },
                            },
                            "service": {
                                "type": "array",
                                "items": {
                                    "type": "string",
                                },
                            },
                            "application": {
                                "type": "array",
                                "items": {
                                    "type": "string",
                                },
                            },
                            "action": {
                                "type": "string",
                                "enum": ["allow", "deny", "drop"],
                            },
                        },
                    },
                },
            },
        },
    },
]


async def seed_builtin_templates(session):
    """Seed builtin templates into database"""
    import os
    from sqlalchemy import select
    from app.models import ConfigTemplate
    import uuid

    templates_dir = os.path.dirname(os.path.abspath(__file__))
    templates_dir = os.path.join(os.path.dirname(templates_dir), "templates")

    for template_def in BUILTIN_TEMPLATES:
        # Check if already exists
        stmt = select(ConfigTemplate).where(
            (ConfigTemplate.slug == template_def["slug"])
            & (ConfigTemplate.vendor == template_def["vendor"])
            & (ConfigTemplate.is_builtin == True)
        )
        result = await session.execute(stmt)
        existing = result.scalar_one_or_none()

        if existing:
            continue

        # Load template file
        template_file = os.path.join(templates_dir, template_def["template_file"])
        with open(template_file, "r") as f:
            template_body = f.read()

        # Create template
        template = ConfigTemplate(
            id=uuid.uuid4(),
            tenant_id=uuid.uuid4(),  # Single default tenant
            slug=template_def["slug"],
            vendor=template_def["vendor"],
            name=template_def["name"],
            description=template_def["description"],
            template_body=template_body,
            parameters_schema=template_def["parameters_schema"],
            is_builtin=True,
            version=1,
        )
        session.add(template)

    await session.commit()
    print("Builtin templates seeded")
