# Document Service - Design Documentation

## Purpose

The Document Service is responsible for managing source documents used in contract assembly and performing AI-powered analysis to extract requirements, deliverables, and recommendations.

## Bounded Context

**Domain**: Document Management and AI Analysis

**Core Responsibilities**:
- Upload and storage of source documents (FPS, OCD, specifications, ILS plans)
- Document parsing and text extraction
- AI-powered requirement analysis
- Deliverable extraction
- Contract type classification
- Document metadata management

## Domain Model

### Aggregates

**Document** (Aggregate Root)
```python
class Document:
    """
    Aggregate root representing a source document.

    Business Rules:
    - Can only be analyzed if status is UPLOADED
    - Security classification cannot be downgraded
    - Cannot delete if referenced by contracts
    """
    def __init__(self, id: DocumentId, tenant_id: TenantId, ...):
        self._id = id
        self._tenant_id = tenant_id
        self._status = DocumentStatus.UPLOADED
        self._requirements: list[Requirement] = []
        self._deliverables: list[Deliverable] = []

    def mark_analyzing(self) -> None:
        """Transition to ANALYZING status."""
        if self._status != DocumentStatus.UPLOADED:
            raise InvalidStateTransition(...)
        self._status = DocumentStatus.ANALYZING

    def mark_analyzed(self, result: AnalysisResult) -> None:
        """Mark analysis complete and store results."""
        if self._status != DocumentStatus.ANALYZING:
            raise InvalidStateTransition(...)
        self._status = DocumentStatus.ANALYZED
        self._analysis_result = result

    def add_requirement(self, requirement: Requirement) -> None:
        """Add extracted requirement."""
        self._requirements.append(requirement)
```

### Entities

**Requirement**
```python
class Requirement:
    """
    Represents a requirement extracted from a document.
    Part of Document aggregate.
    """
    def __init__(
        self,
        id: RequirementId,
        text: str,
        category: RequirementCategory,
        priority: RequirementPriority,
        extracted_from: str,
    ):
        self._id = id
        self._text = text
        self._category = category
        self._priority = priority
        self._extracted_from = extracted_from
```

**Deliverable**
```python
class Deliverable:
    """
    Represents a deliverable extracted from a document.
    Part of Document aggregate.
    """
    def __init__(
        self,
        id: DeliverableId,
        name: str,
        description: str,
        due_date: date | None,
        type: DeliverableType,
    ):
        self._id = id
        self._name = name
        self._description = description
        self._due_date = due_date
        self._type = type
```

### Value Objects

**DocumentId**: UUID wrapper
**TenantId**: UUID wrapper
**DocumentMetadata**: Filename, size, MIME type, page count
**DocumentStatus**: Enum (UPLOADED, ANALYZING, ANALYZED, FAILED)
**DocumentType**: Enum (FPS, OCD, TECHNICAL_SPEC, ILS_PLAN)
**SecurityClassification**: Enum with validation

### Domain Services

**DocumentAnalyzer**
```python
class DocumentAnalyzer:
    """
    Domain service for analyzing documents.
    Coordinates AI analysis and requirement extraction.
    """
    async def analyze(self, document: Document) -> AnalysisResult:
        """
        Analyze document and extract structured information.
        Returns analysis result with requirements and recommendations.
        """
        pass
```

## Architecture Layers

### 1. Domain Layer (`src/domain/`)

Pure business logic, no infrastructure dependencies.

**Structure**:
```
domain/
├── models/
│   ├── document.py          # Document aggregate
│   ├── requirement.py       # Requirement entity
│   ├── deliverable.py       # Deliverable entity
│   └── value_objects.py     # DocumentId, DocumentStatus, etc.
├── services/
│   └── document_analyzer.py # Domain service for analysis
├── repositories/
│   └── document_repository.py # Abstract repository protocol
└── exceptions.py            # Domain-specific exceptions
```

**Key Principles**:
- No FastAPI, SQLAlchemy, or any framework imports
- All classes are pure Python
- Use Protocol for repository interfaces
- Rich domain models (not anemic)
- Encapsulate business rules

### 2. Application Layer (`src/application/`)

Use cases and application orchestration.

**Structure**:
```
application/
├── use_cases/
│   ├── upload_document.py     # Upload document use case
│   ├── analyze_fps.py         # Analyze FPS document
│   ├── extract_deliverables.py # Extract deliverables
│   └── classify_contract.py   # Classify contract type
├── dto/
│   ├── document_dto.py        # Data transfer objects
│   └── analysis_dto.py        # Analysis DTOs
└── ports/
    ├── ai_service.py          # AI service interface
    └── storage_service.py     # Storage service interface
```

**Example Use Case**:
```python
class AnalyzeFPSUseCase:
    """
    Application use case for analyzing FPS documents.

    Orchestrates:
    1. Retrieve document
    2. Invoke AI analysis
    3. Extract requirements
    4. Store results
    5. Update document status
    """
    def __init__(
        self,
        document_repo: DocumentRepository,
        ai_service: AIService,
        analyzer: DocumentAnalyzer,
    ):
        self._document_repo = document_repo
        self._ai_service = ai_service
        self._analyzer = analyzer

    async def execute(self, document_id: str, tenant_id: str) -> AnalysisResultDTO:
        # Retrieve document
        doc = await self._document_repo.find_by_id(
            DocumentId(document_id),
            TenantId(tenant_id),
        )

        # Analyze
        doc.mark_analyzing()
        result = await self._analyzer.analyze(doc)
        doc.mark_analyzed(result)

        # Save
        await self._document_repo.save(doc, TenantId(tenant_id))

        return AnalysisResultDTO.from_domain(result)
```

### 3. Infrastructure Layer (`src/infrastructure/`)

External dependencies and implementations.

**Structure**:
```
infrastructure/
├── persistence/postgres/
│   ├── models.py           # SQLAlchemy models
│   ├── repositories.py     # Repository implementations
│   └── connection.py       # Database connection
├── ai/
│   ├── anthropic_client.py # Claude API client
│   └── embeddings_service.py # Vector embeddings
├── storage/
│   └── s3_adapter.py       # S3 storage
└── message_bus/
    └── rabbitmq_adapter.py # Event bus
```

**Example Repository**:
```python
class PostgresDocumentRepository(DocumentRepository):
    """
    PostgreSQL implementation of document repository.
    Implements tenant isolation automatically.
    """
    async def save(self, document: Document, tenant_id: TenantId) -> None:
        model = DocumentModel.from_domain(document)
        model.tenant_id = tenant_id.value
        self.session.add(model)
        await self.session.commit()

    async def find_by_id(
        self,
        id: DocumentId,
        tenant_id: TenantId,
    ) -> Document | None:
        query = (
            select(DocumentModel)
            .where(DocumentModel.id == id.value)
            .where(DocumentModel.tenant_id == tenant_id.value)
        )
        result = await self.session.execute(query)
        model = result.scalar_one_or_none()
        return model.to_domain() if model else None
```

### 4. Presentation Layer (`src/presentation/`)

FastAPI routes and middleware.

**Structure**:
```
presentation/
├── api/v1/
│   ├── routes/
│   │   ├── documents.py    # Document endpoints
│   │   ├── analysis.py     # Analysis endpoints
│   │   └── health.py       # Health checks
│   └── schemas/
│       ├── request.py      # Pydantic request models
│       └── response.py     # Pydantic response models
├── middleware/
│   ├── auth.py             # JWT authentication
│   ├── tenant.py           # Tenant extraction
│   ├── correlation.py      # Correlation IDs
│   ├── error_handler.py    # Error handling
│   └── logging.py          # Request logging
├── dependencies.py         # FastAPI dependencies
└── main.py                 # FastAPI application
```

**Example Route**:
```python
@router.post("/documents/{document_id}/analyze")
async def analyze_document(
    document_id: str,
    tenant_id: TenantId = Depends(get_tenant_id),
    use_case: AnalyzeFPSUseCase = Depends(get_analyze_use_case),
) -> AnalysisResponse:
    """
    Trigger AI analysis on uploaded document.

    Returns:
        Analysis results with requirements and recommendations
    """
    result = await use_case.execute(document_id, tenant_id.value)
    return AnalysisResponse.from_dto(result)
```

## API Endpoints

### Documents

- `POST /api/v1/documents` - Upload document
- `GET /api/v1/documents` - List documents (filtered by tenant)
- `GET /api/v1/documents/{id}` - Get document details
- `DELETE /api/v1/documents/{id}` - Delete document
- `GET /api/v1/documents/{id}/download` - Download original file

### Analysis

- `POST /api/v1/documents/{id}/analyze` - Trigger AI analysis
- `GET /api/v1/documents/{id}/analysis` - Get analysis results
- `GET /api/v1/documents/{id}/requirements` - Get extracted requirements
- `GET /api/v1/documents/{id}/deliverables` - Get extracted deliverables

### Health

- `GET /health` - Basic health check
- `GET /health/ready` - Readiness check (DB, AI service)

## External Dependencies

### AI Service (Anthropic Claude)

**Purpose**: Document analysis, requirement extraction, classification

**Integration**:
```python
class AnthropicAIService(AIService):
    """
    Anthropic Claude integration for document analysis.
    """
    async def analyze_document(
        self,
        content: str,
        document_type: DocumentType,
    ) -> AIAnalysisResult:
        # Use Claude to analyze document
        # Extract requirements, deliverables, classify contract type
        pass
```

### S3 Storage

**Purpose**: Store uploaded documents

**Integration**:
```python
class S3StorageService(StorageService):
    """S3-compatible storage for documents."""
    async def upload(
        self,
        file: bytes,
        key: str,
        metadata: dict,
    ) -> str:
        # Upload to S3 and return URL
        pass
```

### Vector Database (Pinecone/Weaviate)

**Purpose**: Semantic search across documents

**Integration**: Store document embeddings for similarity search

## Database Schema

```sql
-- Schema: document_schema

CREATE TABLE documents (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    type VARCHAR(50) NOT NULL,
    title TEXT NOT NULL,
    file_url TEXT NOT NULL,
    security_classification VARCHAR(50) NOT NULL,
    status VARCHAR(50) NOT NULL,
    filename TEXT NOT NULL,
    file_size BIGINT NOT NULL,
    mime_type VARCHAR(255),
    page_count INTEGER,
    created_by UUID NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE requirements (
    id UUID PRIMARY KEY,
    document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    tenant_id UUID NOT NULL,
    text TEXT NOT NULL,
    category VARCHAR(50) NOT NULL,
    priority VARCHAR(20) NOT NULL,
    extracted_from TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE deliverables (
    id UUID PRIMARY KEY,
    document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    tenant_id UUID NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    due_date DATE,
    type VARCHAR(50) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Indexes for performance
CREATE INDEX idx_documents_tenant ON documents(tenant_id, created_at DESC);
CREATE INDEX idx_documents_status ON documents(tenant_id, status);
CREATE INDEX idx_requirements_document ON requirements(document_id);
CREATE INDEX idx_deliverables_document ON deliverables(document_id);
```

## Configuration

See `.env.example` for required environment variables:
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `S3_ENDPOINT` - S3 endpoint
- `S3_BUCKET` - Bucket name
- `ANTHROPIC_API_KEY` - Claude API key
- `VECTOR_DB_URL` - Vector database URL
- `JWT_SECRET` - JWT signing secret

## Testing Strategy

### Unit Tests (`tests/unit/`)

Test domain logic and application use cases without infrastructure.

```python
# Test domain logic
async def test_document_can_only_be_analyzed_when_uploaded():
    doc = Document(...)
    doc._status = DocumentStatus.ANALYZED

    with pytest.raises(InvalidStateTransition):
        doc.mark_analyzing()

# Test use case
async def test_analyze_fps_use_case(
    mock_document_repo,
    mock_ai_service,
):
    use_case = AnalyzeFPSUseCase(mock_document_repo, mock_ai_service)
    result = await use_case.execute("doc-id", "tenant-id")

    assert result.contract_type is not None
    assert len(result.requirements) > 0
```

### Integration Tests (`tests/integration/`)

Test infrastructure implementations with real databases (test containers).

```python
@pytest.mark.integration
async def test_postgres_repository_enforces_tenant_isolation():
    repo = PostgresDocumentRepository(test_session)

    # Create docs for two tenants
    doc1 = await repo.save(Document(...), TenantId("tenant-1"))
    doc2 = await repo.save(Document(...), TenantId("tenant-2"))

    # Verify isolation
    result = await repo.find_by_id(doc1.id, TenantId("tenant-2"))
    assert result is None
```

### E2E Tests (`tests/e2e/`)

Test full API flows.

```python
@pytest.mark.e2e
async def test_upload_and_analyze_fps_flow(client):
    # Upload document
    response = await client.post(
        "/api/v1/documents",
        files={"file": fps_content},
        headers={"Authorization": f"Bearer {jwt}"},
    )
    doc_id = response.json()["id"]

    # Trigger analysis
    response = await client.post(
        f"/api/v1/documents/{doc_id}/analyze",
        headers={"Authorization": f"Bearer {jwt}"},
    )

    assert response.status_code == 200
    assert "requirements" in response.json()
```

## Development Workflow

1. **Start infrastructure**: `make docker-up`
2. **Install dependencies**: `uv sync`
3. **Run migrations**: `uv run alembic upgrade head`
4. **Start dev server**: `make dev`
5. **Run tests**: `make test`
6. **Type check**: `make type-check`
7. **Lint**: `make lint`

## Deployment

Railway deployment via `railway.json`:
- Build command: `uv sync --frozen`
- Start command: `uvicorn src.presentation.main:app --host 0.0.0.0 --port $PORT`
- Health check: `/health`

## Future Enhancements

- [ ] Real-time analysis progress updates via WebSocket
- [ ] Batch document processing
- [ ] Custom classification models
- [ ] Document version control
- [ ] OCR for scanned documents
- [ ] Multi-language support
