# ZTP Platform - Development Guide

Complete guide for contributing to the ZTP Platform.

## Project Structure

```
ztp-platform/
├── backend/                          # FastAPI backend
│   ├── app/
│   │   ├── models/                  # SQLAlchemy ORM models
│   │   ├── services/                # Business logic services
│   │   ├── api/v1/                  # API endpoints
│   │   ├── templates/               # Jinja2 configuration templates
│   │   ├── seed/                    # Database seeding
│   │   └── main.py                  # FastAPI app initialization
│   ├── tests/                        # pytest test suite
│   ├── requirements.txt              # Python dependencies
│   ├── pytest.ini                    # pytest configuration
│   └── Dockerfile
├── frontend/                         # React + TypeScript frontend
│   ├── src/
│   │   ├── components/              # React components
│   │   ├── pages/                   # Page components
│   │   ├── api/                     # API client
│   │   ├── test/                    # Test setup
│   │   └── App.tsx                  # Main app component
│   ├── vitest.config.ts             # Vitest configuration
│   ├── package.json                 # Node dependencies
│   └── Dockerfile
├── agent/                           # On-prem discovery agent
│   ├── agent.py                     # Main agent logic
│   └── discovery/                   # Device discovery modules
├── deploy/                          # Deployment scripts
├── docker-compose.cloud.yml         # Cloud deployment compose
├── docker-compose.test.yml          # Test environment compose
├── docker-compose.agent.yml         # Agent deployment compose
├── .gitlab-ci.yml                   # GitLab CI/CD
├── Makefile                         # Development commands
├── API_DOCUMENTATION.md             # API reference
├── TESTING.md                       # Testing guide
└── DEVELOPMENT.md                   # This file

```

## Technology Stack

### Backend
- **Framework**: FastAPI (async Python)
- **ORM**: SQLAlchemy 2.0
- **Database**: PostgreSQL
- **Authentication**: JWT tokens, bcrypt
- **Template Engine**: Jinja2
- **Testing**: pytest, pytest-asyncio

### Frontend
- **Framework**: React 18
- **Language**: TypeScript
- **Build Tool**: Vite
- **UI Framework**: Tailwind CSS
- **HTTP Client**: Axios
- **State Management**: React Query v5
- **Routing**: React Router v6
- **Testing**: Vitest, React Testing Library
- **Icons**: lucide-react

### Infrastructure
- **Containerization**: Docker
- **Orchestration**: Docker Compose
- **CI/CD**: GitLab CI
- **Cloud Target**: DigitalOcean App Platform

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- Git

### Setup Development Environment

```bash
# Clone repository
git clone https://gitlab.com/krish31595/zip-networkdevicesetup.git
cd ztp-platform

# Install dependencies
make install

# Start development environment
make dev

# Backend runs on: http://localhost:8000
# Frontend runs on: http://localhost:3000
```

### Database Setup

```bash
# Run migrations
make db-migrate

# Seed builtin templates
make seed-data

# Check migration status
make db-status
```

## Development Workflow

### Creating a New Feature

1. **Create feature branch**
   ```bash
   git checkout -b feature/new-feature-name
   ```

2. **Implement backend changes**
   - Add models in `backend/app/models/`
   - Add services in `backend/app/services/`
   - Add API endpoints in `backend/app/api/v1/`

3. **Implement frontend changes**
   - Add components in `frontend/src/components/`
   - Add pages in `frontend/src/pages/`
   - Update API client in `frontend/src/api/`

4. **Add tests**
   - Backend: `backend/tests/test_*.py`
   - Frontend: `frontend/src/**/__tests__/*.test.tsx`

5. **Run tests locally**
   ```bash
   make test
   ```

6. **Format code**
   ```bash
   make format
   ```

7. **Commit and push**
   ```bash
   git add .
   git commit -m "feat: add new feature"
   git push origin feature/new-feature-name
   ```

8. **Create merge request on GitLab**

## Backend Development

### Adding a New Endpoint

1. **Create model** (if needed) in `backend/app/models/`:
```python
from app.models.base import Base, TimestampMixin
from sqlalchemy.orm import Mapped, mapped_column

class MyModel(Base, TimestampMixin):
    __tablename__ = "my_models"
    
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(index=True)
    name: Mapped[str]
```

2. **Create service** in `backend/app/services/`:
```python
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

class MyService:
    @staticmethod
    async def get_all(session: AsyncSession):
        stmt = select(MyModel)
        result = await session.execute(stmt)
        return result.scalars().all()
```

3. **Create endpoint** in `backend/app/api/v1/`:
```python
from fastapi import APIRouter, Depends
from app.services.auth_service import get_current_user

router = APIRouter(prefix="/my-items", tags=["my-items"])

@router.get("/")
async def list_items(current_user: User = Depends(get_current_user)):
    return await MyService.get_all()
```

4. **Register in main.py**:
```python
from app.api.v1 import my_items
app.include_router(my_items.router)
```

### Adding Configuration Templates

1. **Create template file** in `backend/app/templates/{vendor}/`:
```jinja2
{# Vendor — Feature #}
{# Required: param1, param2 #}
{% for item in items %}
 configuration {{ item.name }}
{% endfor %}
```

2. **Update seed file** in `backend/app/seed/builtin_templates.py`:
```python
{
    "slug": "feature_name",
    "vendor": "vendor_name",
    "name": "Vendor Feature Name",
    "description": "Configure feature on vendor device",
    "template_file": "vendor_name/feature_name.j2",
    "parameters_schema": {
        "type": "object",
        "required": ["param1", "param2"],
        "properties": {
            "param1": {"type": "string"},
            "param2": {"type": "integer"}
        }
    }
}
```

## Frontend Development

### Adding a New Page

1. **Create page component** in `frontend/src/pages/`:
```typescript
import { useEffect, useState } from 'react'
import { Layout } from '../components/Layout'

export function MyPage() {
  const [data, setData] = useState([])

  useEffect(() => {
    // Fetch data
  }, [])

  return (
    <Layout>
      <div className="p-8">
        <h1 className="text-3xl font-bold">My Page</h1>
        {/* Page content */}
      </div>
    </Layout>
  )
}
```

2. **Add route** in `frontend/src/App.tsx`:
```typescript
import { MyPage } from './pages/MyPage'

<Route 
  path="/my-page" 
  element={<ProtectedRoute><MyPage /></ProtectedRoute>} 
/>
```

3. **Add navigation** in `frontend/src/components/Layout.tsx`:
```typescript
const navItems = [
  { icon: Icon, label: 'My Page', path: '/my-page' },
]
```

## Testing

### Run Tests
```bash
# All tests
make test

# Backend only
make test-backend

# Frontend only
make test-frontend

# With coverage
make test-coverage

# In Docker
make test-docker
```

### Writing Tests

**Backend**:
```python
def test_new_feature(auth_headers):
    response = client.get("/api/v1/feature", headers=auth_headers)
    assert response.status_code == 200
```

**Frontend**:
```typescript
import { render, screen } from '@testing-library/react'

it('should render', () => {
  render(<MyComponent />)
  expect(screen.getByText('Expected')).toBeInTheDocument()
})
```

## Database Migrations

Using Alembic for schema versioning:

```bash
# Create migration
alembic revision --autogenerate -m "Add new table"

# Apply migrations
make db-migrate

# Revert one migration
make db-downgrade

# Check current state
make db-status
```

## Debugging

### Backend
```bash
# Run with Python debugger
python -m pdb backend/app/main.py

# Or use PyCharm/VS Code debugging
```

### Frontend
```bash
# React DevTools browser extension
# VS Code Debugger for Chrome

# Console logs
console.log('Debug:', variable)
```

## Code Style

### Backend
- PEP 8 compliance
- Type hints required
- max-line-length: 100
```bash
make format
```

### Frontend
- ESLint rules
- TypeScript strict mode
- Prettier formatting
```bash
make format
```

## Performance Optimization

### Backend
- Use async/await throughout
- Batch database queries
- Cache frequently accessed templates
- Use connection pooling

### Frontend
- Lazy load pages with React.lazy()
- Optimize images
- Use React Query for data fetching
- Code splitting at route level

## Security Considerations

1. **Authentication**
   - JWT tokens expire after 24 hours
   - Passwords hashed with bcrypt
   - CORS restricted to known origins

2. **Authorization**
   - All endpoints require authentication
   - Multi-tenant isolation via tenant_id
   - Device access limited to device owner

3. **Data Protection**
   - HTTPS in production
   - Database credentials in environment variables
   - No secrets in git repository

4. **API Security**
   - Rate limiting (future)
   - Input validation on all endpoints
   - SQL injection protection via SQLAlchemy ORM

## Deployment

### Local Development
```bash
make dev
```

### Staging
```bash
docker-compose -f docker-compose.cloud.yml up -d
```

### Production
Push to main branch → GitLab CI runs tests → Manual approval for deploy

```bash
git push origin main
```

## Troubleshooting

### Backend Issues
- Check logs: `docker-compose logs backend`
- Database connection: Check DATABASE_URL environment variable
- Migrations: Run `make db-migrate`

### Frontend Issues
- Check browser console for errors
- Clear node_modules: `rm -rf frontend/node_modules && npm install`
- Restart dev server: `npm run dev`

### Database Issues
- Reset database: `docker-compose down -v && docker-compose up`
- Check PostgreSQL: `make shell-psql`

## Contributing

1. Follow code style guidelines
2. Write tests for new features
3. Update documentation
4. Ensure CI/CD passes
5. Request code review
6. Merge approved PRs

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Jinja2 Template Documentation](https://jinja.palletsprojects.com/)

## Support

For questions or issues:
1. Check existing documentation
2. Search GitLab issues
3. Create new issue with detailed description
4. Contact development team
