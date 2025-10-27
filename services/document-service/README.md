# Document Service

ASDEFCON platform service for document management and AI-powered analysis.

## Overview

The Document Service handles:
- Upload and storage of source documents (FPS, OCD, specifications, ILS plans)
- AI-powered document analysis using Claude
- Requirement extraction
- Deliverable identification
- Contract type classification

## Documentation

- [Design Documentation](./DESIGN.md) - Comprehensive architecture and design decisions
- [API Documentation](../../packages/api-contracts/specs/document-service.yaml) - OpenAPI specification

## Quick Start

### Prerequisites

- Python 3.13+
- UV package manager
- PostgreSQL 16+
- Redis
- S3-compatible storage

### Setup

1. **Install dependencies**:
```bash
uv sync
```

2. **Configure environment**:
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. **Run migrations**:
```bash
uv run alembic upgrade head
```

4. **Start development server**:
```bash
make dev
# Or directly:
uv run uvicorn src.presentation.main:app --reload
```

5. **Access API**:
- API: http://localhost:8001
- Docs: http://localhost:8001/docs
- Health: http://localhost:8001/health

## Development

### Project Structure

```
document-service/
├── src/
│   ├── domain/              # Pure business logic
│   │   ├── models/          # Entities and aggregates
│   │   ├── services/        # Domain services
│   │   └── repositories/    # Repository interfaces
│   ├── application/         # Use cases
│   │   ├── use_cases/       # Application logic
│   │   ├── dto/            # Data transfer objects
│   │   └── ports/          # Infrastructure interfaces
│   ├── infrastructure/      # External dependencies
│   │   ├── persistence/    # Database
│   │   ├── ai/             # AI services
│   │   └── storage/        # File storage
│   ├── presentation/        # API layer
│   │   ├── api/v1/         # REST endpoints
│   │   └── middleware/     # Middleware
│   └── tests/              # All tests
├── alembic/                # Database migrations
├── DESIGN.md               # Design documentation
├── pyproject.toml          # Dependencies and config
├── Dockerfile              # Container definition
└── Makefile                # Development tasks
```

### Common Tasks

```bash
# Development
make dev          # Start dev server
make test         # Run all tests
make test-unit    # Run unit tests only
make test-cov     # Run with coverage
make lint         # Lint code
make format       # Format code
make type-check   # Type check with mypy
make check        # Run all checks

# Database
make migrate      # Run migrations
make migrate-create NAME=migration_name  # Create migration

# Deployment
make build        # Build Docker image
make deploy       # Deploy to Railway
```

## Testing

### Run Tests

```bash
# All tests
make test

# By category
pytest -m unit
pytest -m integration
pytest -m e2e

# With coverage
make test-cov
```

### Test Structure

- `tests/unit/` - Fast tests, no external dependencies
- `tests/integration/` - Tests with real database
- `tests/e2e/` - Full API tests

## API Endpoints

### Documents

- `POST /api/v1/documents` - Upload document
- `GET /api/v1/documents` - List documents
- `GET /api/v1/documents/{id}` - Get document
- `DELETE /api/v1/documents/{id}` - Delete document
- `GET /api/v1/documents/{id}/download` - Download file

### Analysis

- `POST /api/v1/documents/{id}/analyze` - Trigger analysis
- `GET /api/v1/documents/{id}/analysis` - Get results
- `GET /api/v1/documents/{id}/requirements` - Get requirements
- `GET /api/v1/documents/{id}/deliverables` - Get deliverables

### Health

- `GET /health` - Health check
- `GET /health/ready` - Readiness check

## Environment Variables

See `.env.example` for all configuration options.

Required:
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `S3_ENDPOINT` - S3 endpoint URL
- `S3_BUCKET` - S3 bucket name
- `ANTHROPIC_API_KEY` - Claude API key
- `JWT_SECRET` - JWT signing secret

## Deployment

### Railway

```bash
# Deploy to Railway
railway up

# Or use CLI
railway deploy
```

### Docker

```bash
# Build image
docker build -t document-service .

# Run container
docker run -p 8000:8000 \
  -e DATABASE_URL=... \
  -e REDIS_URL=... \
  document-service
```

## Architecture

This service follows **Domain-Driven Design** with **Clean Architecture**:

- **Domain**: Pure business logic
- **Application**: Use cases and orchestration
- **Infrastructure**: External dependencies
- **Presentation**: FastAPI routes

See [DESIGN.md](./DESIGN.md) for detailed architecture documentation.

## Key Technologies

- **FastAPI**: Web framework
- **SQLAlchemy 2.0**: ORM with async support
- **Anthropic SDK**: Claude AI integration
- **UV**: Package management
- **Pydantic**: Data validation
- **Alembic**: Database migrations
- **structlog**: Structured logging

## Contributing

1. Follow DDD principles
2. Write tests for all new code
3. Use type hints everywhere
4. Run `make check` before committing
5. Update documentation

## License

MIT
