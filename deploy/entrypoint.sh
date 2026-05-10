#!/bin/bash
set -e

echo "Running database migrations..."
cd /app
alembic upgrade head

echo "Seeding admin user..."
python -c "import asyncio; from app.seed.admin_user import seed_admin_user; asyncio.run(seed_admin_user())"

echo "Seeding built-in templates..."
python -c "import asyncio; from app.database import AsyncSessionLocal; from app.seed.builtin_templates import seed_builtin_templates; asyncio.run(seed_builtin_templates(AsyncSessionLocal()))"

echo "Starting ZTP Platform API..."
uvicorn app.main:app --host 0.0.0.0 --port 8000
