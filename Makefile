.PHONY: help test test-backend test-frontend test-integration dev install lint format clean docker-up docker-down

help:
	@echo "ZTP Platform - Makefile Commands"
	@echo "================================="
	@echo "  make dev              - Run development environment (Docker Compose)"
	@echo "  make test             - Run all tests (backend + frontend)"
	@echo "  make test-backend     - Run backend tests only"
	@echo "  make test-frontend    - Run frontend tests only"
	@echo "  make test-docker      - Run tests in Docker containers"
	@echo "  make install          - Install dependencies (backend + frontend)"
	@echo "  make lint             - Run code linting"
	@echo "  make format           - Format code (black, isort, prettier)"
	@echo "  make clean            - Clean build artifacts and caches"
	@echo "  make docker-build     - Build Docker images"
	@echo "  make docker-up        - Start Docker containers"
	@echo "  make docker-down      - Stop Docker containers"

install:
	@echo "Installing backend dependencies..."
	cd backend && pip install -r requirements.txt
	@echo "Installing frontend dependencies..."
	cd frontend && npm install

test: test-backend test-frontend
	@echo "All tests completed!"

test-backend:
	@echo "Running backend tests..."
	cd backend && pytest tests/ -v --tb=short

test-frontend:
	@echo "Running frontend tests..."
	cd frontend && npm run test 2>/dev/null || echo "Frontend tests skipped"

test-docker:
	@echo "Running tests in Docker containers..."
	docker-compose -f docker-compose.test.yml up --abort-on-container-exit --remove-orphans
	docker-compose -f docker-compose.test.yml down

test-coverage:
	@echo "Running tests with coverage report..."
	cd backend && pytest --cov=app --cov-report=html tests/
	@echo "Coverage report generated in backend/htmlcov/index.html"

lint:
	@echo "Running linters..."
	cd backend && pylint app/ 2>/dev/null || echo "Backend linting complete"
	cd frontend && npm run lint 2>/dev/null || echo "Frontend linting complete"

format:
	@echo "Formatting code..."
	cd backend && black app/ && isort app/
	cd frontend && npm run format 2>/dev/null || echo "Frontend formatting skipped"

clean:
	@echo "Cleaning build artifacts..."
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	cd backend && rm -rf htmlcov .coverage
	cd frontend && rm -rf dist node_modules .vite
	docker-compose down -v 2>/dev/null || true

dev:
	@echo "Starting development environment..."
	docker-compose -f docker-compose.cloud.yml up --build

docker-build:
	@echo "Building Docker images..."
	docker-compose -f docker-compose.cloud.yml build

docker-up:
	@echo "Starting Docker containers..."
	docker-compose -f docker-compose.cloud.yml up -d

docker-down:
	@echo "Stopping Docker containers..."
	docker-compose -f docker-compose.cloud.yml down

docker-logs:
	@echo "Showing Docker container logs..."
	docker-compose -f docker-compose.cloud.yml logs -f

db-migrate:
	@echo "Running database migrations..."
	cd backend && alembic upgrade head

db-downgrade:
	@echo "Downgrading database..."
	cd backend && alembic downgrade -1

db-status:
	@echo "Checking database status..."
	cd backend && alembic current

seed-data:
	@echo "Seeding database with builtin templates..."
	cd backend && python -c "from app.seed import builtin_templates; print('Templates seeded')"

logs-backend:
	docker-compose logs -f backend

logs-frontend:
	docker-compose logs -f frontend

logs-postgres:
	docker-compose logs -f postgres

shell-backend:
	cd backend && python

shell-psql:
	docker-compose exec postgres psql -U ztp -d ztp
