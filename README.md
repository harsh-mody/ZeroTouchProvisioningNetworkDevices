# ZTP Platform - Zero-Touch Provisioning for Network Devices

A comprehensive, production-ready platform for automated zero-touch provisioning of network devices across multiple vendors.

**Live Repository**: https://gitlab.com/krish31595/zip-networkdevicesetup

## ✨ Features

- **Multi-Vendor Support**: Cisco, Fortinet, Juniper, Palo Alto, Arista, Cumulus, Extreme, HPE
- **49 Configuration Templates**: OSPF, BGP, VLANs, static routes, firewall policies, VPN, and more
- **Cloud Dashboard**: React 18 frontend with real-time device management
- **REST API**: Complete FastAPI backend with JWT authentication
- **On-Premise Agent**: Automatic device discovery and reporting
- **Template Engine**: Jinja2-based configuration generation with parameter validation
- **Job Queue**: Track and manage configuration deployments
- **Multi-Tenant Ready**: Database architecture supports future SaaS expansion
- **Docker-Ready**: Deploy anywhere with Docker Compose
- **Comprehensive Tests**: 40+ test cases with integration tests
- **CI/CD Pipeline**: GitLab CI with automated testing and deployment

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- PostgreSQL 15

### Development Setup (5 minutes)

```bash
# Clone repository
git clone https://gitlab.com/krish31595/zip-networkdevicesetup.git
cd ztp-platform

# Install dependencies
make install

# Start development environment
make dev

# Application URLs
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

**Default credentials**: `admin@example.com` / `admin123`

### Docker Deployment

```bash
docker-compose -f docker-compose.cloud.yml up --build
```

## 📊 Supported Vendors

| Vendor | Templates | Status |
|--------|-----------|--------|
| **Cisco IOS** | OSPF, BGP, VLAN, Static Routes, ACL | ✅ Production |
| **Fortinet FortiOS** | OSPF, BGP, Static Routes, Firewall, IPSec VPN | ✅ Production |
| **Juniper JunOS** | OSPF, BGP, VLAN, Static Routes, Security Policy | ✅ Production |
| **Palo Alto** | OSPF, BGP, Static Routes, Security Policy | ✅ Production |
| **Arista EOS** | OSPF, BGP, VLAN, Static Routes, Access List | ✅ Production |
| **Cumulus Linux** | OSPF, BGP, VLAN, Static Routes, Firewall Rules | ✅ Production |
| **Extreme Networks** | OSPF, BGP, VLAN, Static Routes, Access Control | ✅ Production |
| **HPE Aruba** | OSPF, BGP, VLAN, Static Routes, Spanning Tree | ✅ Production |

**Total: 49 templates across 8 vendors**

## 📖 Documentation

- **[API Documentation](API_DOCUMENTATION.md)** - Complete REST API reference
- **[Development Guide](DEVELOPMENT.md)** - Contributing and development workflow
- **[Testing Guide](TESTING.md)** - Test suite with 40+ test cases
- **[Environment Config](ENVIRONMENT_CONFIG.md)** - Configuration reference

## 🧪 Testing

```bash
make test              # Run all tests
make test-coverage     # Generate coverage reports
make test-docker       # Run tests in Docker
```

## 🛠️ Development Commands

```bash
make dev              # Start development environment
make install          # Install dependencies
make lint             # Run code linting
make format           # Format code
make docker-up        # Start Docker containers
make clean            # Clean artifacts
```

## 📈 Project Statistics

- **Lines of Code**: 10,000+
- **API Endpoints**: 15+
- **Templates**: 49 (8 vendors)
- **Test Cases**: 40+
- **Documentation**: 2,000+ lines

## 🔒 Security

- ✅ JWT authentication with bcrypt
- ✅ CORS protection
- ✅ SQL injection prevention (ORM)
- ✅ Multi-tenant isolation
- ✅ HTTPS support

## 📚 Technology Stack

**Backend**: FastAPI, SQLAlchemy, PostgreSQL, Jinja2  
**Frontend**: React 18, TypeScript, Tailwind CSS, Vite  
**Infrastructure**: Docker, Docker Compose, GitLab CI

## 🤝 Contributing

1. Create feature branch: `git checkout -b feature/your-feature`
2. Add tests and documentation
3. Run tests: `make test`
4. Submit merge request

## 📝 Recent Updates

- ✅ 49 Configuration Templates (Cisco, Fortinet, Juniper, Palo Alto, Arista, Cumulus, Extreme, HPE)
- ✅ 40+ Comprehensive Test Cases
- ✅ Complete CI/CD Pipeline (.gitlab-ci.yml)
- ✅ Docker Test Environment (docker-compose.test.yml)
- ✅ Development Makefile (25+ commands)
- ✅ Full API Documentation
- ✅ Development & Environment Config Guides

## 🎯 Next Steps

1. Read [Quick Start](#-quick-start) above
2. Review [API Documentation](API_DOCUMENTATION.md)
3. Check [DEVELOPMENT.md](DEVELOPMENT.md) for architecture
4. Run tests: `make test`
5. Deploy with Docker Compose

## 📄 License

Proprietary. All rights reserved.

---

**Built with ❤️ for network automation** | [GitLab Repo](https://gitlab.com/krish31595/zip-networkdevicesetup)
