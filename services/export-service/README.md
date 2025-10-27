# Export Service

ASDEFCON platform service for contract document generation.

## Overview

Generates properly formatted ASDEFCON Word documents from assembled contracts.

See [DESIGN.md](./DESIGN.md) for detailed architecture.

## Quick Start

```bash
uv sync
cp .env.example .env
make dev  # Runs on port 8005
```

## Key Features

- Word document generation (python-docx)
- ASDEFCON template formatting
- PDF export
- Version control
- Export history

## API Endpoints

- `POST /api/v1/exports` - Generate document
- `GET /api/v1/exports/{id}` - Download export
- `GET /api/v1/exports/{id}/status` - Check export status
