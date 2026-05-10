#!/bin/bash
set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check for Python 3.11+
check_python() {
    if ! command -v python3 &> /dev/null; then
        echo -e "${RED}Python 3 is not installed. Please install Python 3.11 or later.${NC}"
        exit 1
    fi

    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
    REQUIRED_VERSION="3.11"

    if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
        echo -e "${RED}Python 3.11 or later is required. You have Python $PYTHON_VERSION.${NC}"
        exit 1
    fi

    echo -e "${GREEN}✓ Python $PYTHON_VERSION detected${NC}"
}

# Install system dependencies
install_dependencies() {
    echo -e "${YELLOW}Installing system dependencies...${NC}"

    if command -v apt-get &> /dev/null; then
        sudo apt-get update
        sudo apt-get install -y python3-venv snmp openssh-client curl
    elif command -v yum &> /dev/null; then
        sudo yum install -y python3-venv net-snmp openssh-clients curl
    elif command -v brew &> /dev/null; then
        brew install python@3.11 net-snmp openssh-client curl
    else
        echo -e "${RED}Unsupported package manager. Please install manually:${NC}"
        echo "  - python3-venv"
        echo "  - snmp"
        echo "  - openssh-client"
        exit 1
    fi

    echo -e "${GREEN}✓ System dependencies installed${NC}"
}

# Create installation directory and virtual environment
setup_venv() {
    INSTALL_DIR="/opt/ztp-agent"
    ENV_DIR="$INSTALL_DIR/venv"

    echo -e "${YELLOW}Setting up agent in $INSTALL_DIR...${NC}"

    if [ -d "$INSTALL_DIR" ]; then
        echo -e "${YELLOW}Directory $INSTALL_DIR already exists. Upgrading...${NC}"
    else
        sudo mkdir -p "$INSTALL_DIR"
    fi

    if [ ! -d "$ENV_DIR" ]; then
        sudo python3 -m venv "$ENV_DIR"
        echo -e "${GREEN}✓ Virtual environment created${NC}"
    else
        echo -e "${YELLOW}Virtual environment already exists, skipping creation${NC}"
    fi
}

# Install Python dependencies
install_python_deps() {
    echo -e "${YELLOW}Installing Python dependencies...${NC}"

    VENV_PYTHON="/opt/ztp-agent/venv/bin/python"
    VENV_PIP="/opt/ztp-agent/venv/bin/pip"

    sudo $VENV_PIP install --upgrade pip setuptools wheel

    # Get the current directory (script location)
    SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

    if [ -f "$SCRIPT_DIR/pyproject.toml" ]; then
        sudo $VENV_PIP install -e "$SCRIPT_DIR"
    else
        echo -e "${RED}pyproject.toml not found in $SCRIPT_DIR${NC}"
        exit 1
    fi

    echo -e "${GREEN}✓ Python dependencies installed${NC}"
}

# Prompt for configuration
configure_agent() {
    echo -e "\n${YELLOW}Configuring ZTP Agent...${NC}"

    CONFIG_DIR="/etc/opt/ztp-agent"
    ENV_FILE="$CONFIG_DIR/.env"

    sudo mkdir -p "$CONFIG_DIR"

    # Read configuration from user
    read -p "Backend server URL (default: http://localhost:8000): " BACKEND_URL
    BACKEND_URL=${BACKEND_URL:-http://localhost:8000}

    read -p "Agent API key: " API_KEY
    if [ -z "$API_KEY" ]; then
        echo -e "${RED}API key is required!${NC}"
        exit 1
    fi

    read -p "Agent name (default: on-prem-agent): " AGENT_NAME
    AGENT_NAME=${AGENT_NAME:-on-prem-agent}

    read -p "Subnet CIDR to scan (default: 192.168.1.0/24): " SUBNET_CIDR
    SUBNET_CIDR=${SUBNET_CIDR:-192.168.1.0/24}

    read -p "SSH username (default: admin): " SSH_USER
    SSH_USER=${SSH_USER:-admin}

    read -sp "SSH password: " SSH_PASS
    echo

    read -p "SNMP community string (default: public): " SNMP_COMMUNITY
    SNMP_COMMUNITY=${SNMP_COMMUNITY:-public}

    read -p "Enable SSL verification for HTTPS (default: true): " SSL_VERIFY
    SSL_VERIFY=${SSL_VERIFY:-true}

    # Write .env file
    sudo tee "$ENV_FILE" > /dev/null <<EOF
ZTP_BACKEND_URL=$BACKEND_URL
ZTP_API_KEY=$API_KEY
ZTP_AGENT_NAME=$AGENT_NAME
ZTP_SUBNET_CIDR=$SUBNET_CIDR
ZTP_SSH_USERNAME=$SSH_USER
ZTP_SSH_PASSWORD=$SSH_PASS
ZTP_SNMP_COMMUNITY=$SNMP_COMMUNITY
ZTP_SSL_VERIFY=$SSL_VERIFY
EOF

    sudo chmod 600 "$ENV_FILE"
    echo -e "${GREEN}✓ Configuration saved to $ENV_FILE${NC}"
}

# Create systemd service
create_systemd_service() {
    echo -e "${YELLOW}Creating systemd service...${NC}"

    SERVICE_FILE="/etc/systemd/system/ztp-agent.service"

    sudo tee "$SERVICE_FILE" > /dev/null <<'EOF'
[Unit]
Description=ZTP Platform Agent
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=root
EnvironmentFile=/etc/opt/ztp-agent/.env
ExecStart=/opt/ztp-agent/venv/bin/python -m ztp_agent.main
Restart=on-failure
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

    sudo systemctl daemon-reload
    echo -e "${GREEN}✓ Systemd service created${NC}"
}

# Main installation flow
main() {
    echo -e "${GREEN}╔════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║   ZTP Platform Agent Installer        ║${NC}"
    echo -e "${GREEN}╚════════════════════════════════════════╝${NC}\n"

    check_python
    install_dependencies
    setup_venv
    install_python_deps
    configure_agent
    create_systemd_service

    echo -e "\n${GREEN}✓ Installation complete!${NC}\n"
    echo -e "To start the agent:"
    echo -e "  ${YELLOW}sudo systemctl start ztp-agent${NC}"
    echo -e "  ${YELLOW}sudo systemctl enable ztp-agent${NC}"
    echo -e "\nTo check status:"
    echo -e "  ${YELLOW}sudo systemctl status ztp-agent${NC}"
    echo -e "\nTo view logs:"
    echo -e "  ${YELLOW}sudo journalctl -u ztp-agent -f${NC}"
}

# Require sudo for installation
if [ "$EUID" -ne 0 ] && ! sudo -n true 2>/dev/null; then
    echo -e "${RED}This script requires sudo privileges. Please enter your password.${NC}"
fi

main
