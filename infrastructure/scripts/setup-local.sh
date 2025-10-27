#!/bin/bash
# Local development environment setup script for ASDEFCON platform

set -e

echo "🚀 Setting up ASDEFCON local development environment..."

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Check prerequisites
echo -e "${BLUE}Checking prerequisites...${NC}"

command -v docker >/dev/null 2>&1 || { echo "❌ Docker is required but not installed."; exit 1; }
command -v docker-compose >/dev/null 2>&1 || { echo "❌ Docker Compose is required but not installed."; exit 1; }
command -v uv >/dev/null 2>&1 || { echo "❌ UV is required but not installed. Install from https://github.com/astral-sh/uv"; exit 1; }
command -v node >/dev/null 2>&1 || { echo "❌ Node.js is required but not installed."; exit 1; }

echo -e "${GREEN}✓ All prerequisites installed${NC}"

# Start infrastructure services
echo -e "${BLUE}Starting infrastructure services (PostgreSQL, Redis, RabbitMQ, MinIO)...${NC}"
docker-compose up -d postgres redis rabbitmq minio pgadmin

# Wait for services to be ready
echo -e "${YELLOW}Waiting for services to be ready...${NC}"
sleep 10

# Install Python service dependencies
echo -e "${BLUE}Installing Python service dependencies...${NC}"
for service in document-service clause-service compliance-service collaboration-service export-service; do
    echo "  Installing $service..."
    cd "services/$service" && uv sync && cd ../..
done

# Install frontend dependencies
echo -e "${BLUE}Installing frontend dependencies...${NC}"
cd apps/web && npm install && cd ../..

# Install shared package dependencies
echo -e "${BLUE}Installing shared package dependencies...${NC}"
cd packages/shared && npm install && cd ../..

# Create .env files from examples
echo -e "${BLUE}Creating .env files from examples...${NC}"
for service in services/*/; do
    if [ -f "$service/.env.example" ] && [ ! -f "$service/.env" ]; then
        cp "$service/.env.example" "$service/.env"
        echo "  Created $service/.env"
    fi
done

if [ ! -f "apps/web/.env.local" ]; then
    cp apps/web/.env.example apps/web/.env.local
    echo "  Created apps/web/.env.local"
fi

# Run database migrations
echo -e "${BLUE}Running database migrations...${NC}"
for service in services/*/; do
    if [ -f "$service/alembic.ini" ]; then
        echo "  Running migrations for $(basename $service)..."
        cd "$service" && uv run alembic upgrade head && cd ../..
    fi
done

echo ""
echo -e "${GREEN}✅ Local development environment setup complete!${NC}"
echo ""
echo -e "${BLUE}Available services:${NC}"
echo "  - PostgreSQL: localhost:5432 (user: asdefcon, db: asdefcon)"
echo "  - Redis: localhost:6379"
echo "  - RabbitMQ: localhost:5672 (Management UI: http://localhost:15672)"
echo "  - MinIO: localhost:9000 (Console: http://localhost:9001)"
echo "  - pgAdmin: http://localhost:5050"
echo ""
echo -e "${BLUE}To start development:${NC}"
echo "  make dev           # Start all services"
echo "  make dev-services  # Start backend services only"
echo "  make dev-web       # Start frontend only"
echo ""
echo -e "${YELLOW}Note: Edit .env files in each service to configure API keys and secrets${NC}"
