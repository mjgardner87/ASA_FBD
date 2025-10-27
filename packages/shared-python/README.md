# ASDEFCON Shared Python Components

Shared domain patterns, value objects, and utilities for all ASDEFCON Python services.

## Installation

From a service directory:

```bash
uv add --editable ../../packages/shared-python
```

## Components

### Domain Patterns

Base classes for Domain-Driven Design:

- **ValueObject**: Immutable objects defined by their attributes
- **Entity**: Objects with identity that persist over time
- **AggregateRoot**: Entities that serve as consistency boundaries

### Common Value Objects

- **TenantId**: Multi-tenant identifier
- **UserId**: User identifier
- **Email**: Email address with validation

### Domain Exceptions

- **DomainException**: Base domain exception
- **ValidationError**: Domain validation failures
- **InvalidStateTransition**: Invalid state changes
- **EntityNotFound**: Entity not found errors
- **InvariantViolation**: Business rule violations

## Usage

```python
from asdefcon_shared.domain import AggregateRoot, TenantId, ValidationError
from dataclasses import dataclass, field
from uuid import UUID

@dataclass
class Document(AggregateRoot):
    tenant_id: TenantId
    title: str
    status: str = "UPLOADED"

    def mark_analyzed(self) -> None:
        if self.status != "ANALYZING":
            raise InvalidStateTransition("Can only mark as analyzed from ANALYZING state")
        self.status = "ANALYZED"
        self._increment_version()
```

## Development

```bash
# Install dependencies
uv sync

# Run type checking
mypy src

# Run linting
ruff check src

# Run formatting
ruff format src
```
