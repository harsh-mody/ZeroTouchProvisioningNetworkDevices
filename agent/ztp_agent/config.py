from pydantic_settings import BaseSettings


class AgentSettings(BaseSettings):
    backend_url: str = "http://localhost:8000"
    api_key: str = ""
    subnet_cidr: str = "192.168.1.0/24"
    agent_name: str = "default-agent"
    poll_interval: int = 15
    discovery_interval: int = 300
    heartbeat_interval: int = 60
    ssh_username: str = "admin"
    ssh_password: str = ""
    ssh_port: int = 22
    snmp_community: str = "public"
    snmp_port: int = 161
    ssl_verify: bool = True

    class Config:
        env_file = ".env"
        env_prefix = "ZTP_"
        case_sensitive = False


settings = AgentSettings()
