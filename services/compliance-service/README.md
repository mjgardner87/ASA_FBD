# Compliance Service

ASDEFCON platform service for compliance rules and contract validation.

## Overview

Manages compliance rules and validates contracts against procurement standards.

See [DESIGN.md](./DESIGN.md) for detailed architecture.

## Quick Start

```bash
uv sync
cp .env.example .env
make dev  # Runs on port 8003
```

## Key Features

- Rules engine for compliance checking
- Contract validation
- Audit trail logging
- Security classification validation
- Real-time validation

## API Endpoints

- `POST /api/v1/validate` - Validate contract
- `GET /api/v1/rules` - List compliance rules
- `POST /api/v1/rules` - Create rule
- `GET /api/v1/audit-trail/{contract_id}` - Get audit history
