# Collaboration Service

ASDEFCON platform service for comments, reviews, and workflows.

## Overview

Enables collaborative contract review with comments, approval workflows, and notifications.

See [DESIGN.md](./DESIGN.md) for detailed architecture.

## Quick Start

```bash
uv sync
cp .env.example .env
make dev  # Runs on port 8004
```

## Key Features

- Threaded comments
- Review cycles
- Approval workflows
- Real-time updates (WebSocket ready)
- Notifications

## API Endpoints

- `POST /api/v1/comments` - Create comment
- `GET /api/v1/contracts/{id}/comments` - List comments
- `POST /api/v1/reviews` - Create review
- `GET /api/v1/workflows/{id}` - Get workflow status
