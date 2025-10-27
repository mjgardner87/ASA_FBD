# Clause Service

ASDEFCON platform service for clause library management and AI-powered recommendations.

## Overview

Manages contract clauses, dependencies, and provides intelligent clause recommendations.

See [DESIGN.md](./DESIGN.md) for detailed architecture.

## Quick Start

```bash
uv sync
cp .env.example .env
make dev  # Runs on port 8002
```

## Key Features

- Clause library management
- Dependency resolution (REQUIRES, CONFLICTS_WITH, SUPERSEDES)
- AI-powered clause recommendations
- Template version management
- Semantic search

## API Endpoints

- `GET /api/v1/clauses` - List/search clauses
- `POST /api/v1/clauses` - Create clause
- `GET /api/v1/clauses/{id}` - Get clause details
- `GET /api/v1/clauses/{id}/dependencies` - Get dependencies
- `POST /api/v1/clauses/recommend` - Get AI recommendations
