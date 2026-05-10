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
