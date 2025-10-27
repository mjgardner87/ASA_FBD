# Architecture Documentation

## Overview

The ASDEFCON platform is built using **Domain-Driven Design (DDD)** with **Clean Architecture** principles, deployed as independently scalable microservices.

## Core Principles

### 1. Domain-Driven Design

Each service is organized around a clear bounded context:

- **Document Service**: Document management and AI analysis
- **Clause Service**: Clause library and recommendations
- **Compliance Service**: Rules and validation
- **Collaboration Service**: Comments, reviews, workflows
- **Export Service**: Document generation

### 2. Clean Architecture Layers

```
┌─────────────────────────────────────┐
│      Presentation Layer              │  ← FastAPI routes, middleware
├─────────────────────────────────────┤
│      Application Layer               │  ← Use cases, DTOs, orchestration
├─────────────────────────────────────┤
│      Domain Layer                    │  ← Pure business logic, entities
├─────────────────────────────────────┤
│      Infrastructure Layer            │  ← DB, AI, storage, external APIs
└─────────────────────────────────────┘
```

**Dependency Rule**: Inner layers never depend on outer layers.

### 3. Technology Stack

**Backend (Python 3.13)**
- UV: Package management
- FastAPI: Web framework
- SQLAlchemy 2.0: ORM with async support
- Pydantic: Data validation
- Anthropic SDK: AI integration
- structlog: Structured logging

**Frontend (TypeScript)**
- Next.js 15: React framework
- React Flow: Dependency visualization
- Zustand: State management
- TanStack Query: Server state
- Tailwind + shadcn/ui: Styling

**Infrastructure**
- PostgreSQL: Primary database
- Redis: Caching and sessions
- S3: Object storage
- Railway: Deployment platform

## Service Architecture

### Communication Patterns

**Synchronous**: REST APIs for request-response
**Asynchronous**: Message bus (RabbitMQ) for events

### Multi-Tenancy

All services support multi-tenancy:
- `tenant_id` in all domain entities
- JWT carries tenant context
- Row-level security in database
- Middleware enforces tenant isolation

### Security

- JWT-based authentication
- Role-based access control (RBAC)
- Row-level security
- Audit logging on all mutations
- Security classifications (OFFICIAL, PROTECTED, SECRET, TOP SECRET)

## Architecture Decision Records

See [ADR](./adr/) directory for detailed design decisions:

- [001: Domain-Driven Design Architecture](./adr/001-ddd-architecture.md)
- [002: Microservices Boundaries](./adr/002-microservices-boundaries.md)
- [003: UV for Python Tooling](./adr/003-uv-tooling.md)
- [004: Multi-Tenancy Strategy](./adr/004-multi-tenancy.md)

## Domain Model

See [Domain Model](./domain-model.md) for detailed entity relationships.

## Service Boundaries

See [Service Boundaries](./service-boundaries.md) for microservice decomposition details.

## Data Flow

See [Data Flow](./data-flow.md) for end-to-end flow diagrams.

## Diagrams

### High-Level System Architecture

```
┌──────────┐
│  Client  │
└────┬─────┘
     │
     ▼
┌─────────────────────────────────────────┐
│         Next.js Frontend (Web)          │
│  (Contract Workspace, Clause Library,   │
│   Validation Dashboard)                 │
└────┬────────────────────────────────────┘
     │
     │ REST APIs
     │
     ▼
┌─────────────────────────────────────────┐
│         API Gateway / Load Balancer     │
└─┬───┬───┬───┬───┬───────────────────────┘
  │   │   │   │   │
  ▼   ▼   ▼   ▼   ▼
┌───┐┌───┐┌───┐┌───┐┌───┐
│Doc││Cls││Cmp││Col││Exp│  ← Microservices
└─┬─┘└─┬─┘└─┬─┘└─┬─┘└─┬─┘
  │    │    │    │    │
  └────┴────┴────┴────┘
         │
         ▼
  ┌──────────────┐
  │  PostgreSQL  │
  │    Redis     │
  │      S3      │
  └──────────────┘
```

### Service Layer Architecture

```
Service (e.g., Document Service)
│
├── src/
│   ├── domain/              # Business logic
│   │   ├── models/          # Entities, value objects
│   │   ├── services/        # Domain services
│   │   └── repositories/    # Abstract interfaces
│   │
│   ├── application/         # Use cases
│   │   ├── use_cases/       # Application logic
│   │   ├── dto/            # Data transfer objects
│   │   └── ports/          # Infrastructure interfaces
│   │
│   ├── infrastructure/      # External dependencies
│   │   ├── persistence/    # Database implementations
│   │   ├── ai/             # AI service clients
│   │   ├── storage/        # S3 clients
│   │   └── message_bus/    # Event bus
│   │
│   └── presentation/        # API layer
│       ├── api/v1/         # REST endpoints
│       ├── middleware/     # Auth, logging, etc.
│       └── main.py         # FastAPI app
```

## Key Design Decisions

### 1. Microservices vs Monolith

**Decision**: Microservices

**Rationale**:
- Independent deployment and scaling
- Team autonomy
- Technology flexibility
- Failure isolation
- Railway's architecture supports this well

### 2. DDD with Clean Architecture

**Decision**: Strict layer separation with DDD

**Rationale**:
- Complex domain warrants DDD approach
- Testability through dependency inversion
- Clear boundaries prevent coupling
- Domain logic isolated from infrastructure

### 3. Python 3.13 with UV

**Decision**: Latest Python with modern tooling

**Rationale**:
- Performance improvements
- Better type hints
- UV: Fast, reliable dependency management
- Industry moving to UV from pip/poetry

### 4. Type Safety Everywhere

**Decision**: Strict type checking (MyPy, TypeScript strict)

**Rationale**:
- Catch errors at compile time
- Better IDE support
- Self-documenting code
- Required for Defence-grade reliability

## Future Considerations

- GraphQL API layer
- Event sourcing for audit trail
- CQRS for read-heavy operations
- Kubernetes deployment option
- Real-time collaboration via WebSockets

## References

- [Domain-Driven Design](https://www.domainlanguage.com/ddd/)
- [Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)
- [FastAPI Best Practices](https://fastapi.tiangolo.com/tutorial/)
- [Railway Documentation](https://docs.railway.app/)
