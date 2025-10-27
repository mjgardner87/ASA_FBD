# Domain Model

Core domain entities and their relationships across the ASDEFCON platform.

## Entity Relationship Overview

```
┌─────────────┐
│   Tenant    │
└──────┬──────┘
       │ owns
       ▼
┌─────────────┐       ┌──────────────┐
│  Contract   │◄─────►│   Document   │
│  (Assembly) │ uses  │   (Source)   │
└──────┬──────┘       └──────────────┘
       │
       │ contains
       ▼
┌─────────────┐       ┌──────────────┐
│   Clause    │◄─────►│  Dependency  │
└──────┬──────┘ has   └──────────────┘
       │
       ├──────► Validation ──► Rule
       │
       └──────► Comment ──► Review ──► Workflow
```

## Domain Entities by Service

### Document Service

**Document** (Aggregate Root)
- ID: UUID
- Tenant ID: UUID
- Type: FPS | OCD | TECHNICAL_SPEC | ILS_PLAN
- Title: string
- File URL: string
- Security Classification: OFFICIAL | PROTECTED | SECRET | TOP_SECRET
- Status: UPLOADED | ANALYZING | ANALYZED | FAILED
- Metadata: DocumentMetadata
- Created/Updated timestamps

**Requirement** (Entity)
- ID: UUID
- Document ID: UUID
- Text: string
- Category: FUNCTIONAL | PERFORMANCE | TECHNICAL
- Priority: HIGH | MEDIUM | LOW
- Extracted from: string (page/section reference)

**Deliverable** (Entity)
- ID: UUID
- Document ID: UUID
- Name: string
- Description: string
- Due Date: date (optional)
- Type: HARDWARE | SOFTWARE | DOCUMENT | SERVICE

**AnalysisResult** (Value Object)
- Contract Type: string
- Complexity Score: float (0-1)
- Key Requirements: list[string]
- Recommended Clauses: list[UUID]
- Risk Factors: list[string]

### Clause Service

**Clause** (Aggregate Root)
- ID: UUID
- Tenant ID: UUID
- Template Version: ASDEFCON_2021 | ASDEFCON_2024
- Clause Number: string
- Title: string
- Text: string (rich text/markdown)
- Category: MANDATORY | RECOMMENDED | OPTIONAL
- Tags: list[string]
- Usage Count: integer
- Last Updated: timestamp

**ClauseDependency** (Entity)
- ID: UUID
- Source Clause ID: UUID
- Target Clause ID: UUID
- Type: REQUIRES | CONFLICTS_WITH | SUPERSEDES | RECOMMENDS
- Reason: string

**Template** (Entity)
- ID: UUID
- Version: string
- Name: string
- Clauses: list[ClauseReference]
- Is Active: boolean

**Recommendation** (Value Object)
- Clause ID: UUID
- Confidence: float (0-1)
- Reason: string
- Alternative Clauses: list[UUID]

### Compliance Service

**Rule** (Aggregate Root)
- ID: UUID
- Tenant ID: UUID
- Name: string
- Description: string
- Type: MANDATORY_CLAUSE | VALUE_THRESHOLD | CLASSIFICATION_REQUIREMENT
- Severity: ERROR | WARNING | INFO
- Condition: JSON (rules engine format)
- Enabled: boolean

**ValidationResult** (Entity)
- ID: UUID
- Contract ID: UUID
- Rule ID: UUID
- Status: VALID | WARNING | ERROR
- Message: string
- Details: JSON
- Validated At: timestamp

**AuditTrail** (Entity)
- ID: UUID
- Tenant ID: UUID
- Resource Type: string
- Resource ID: UUID
- Action: string
- User ID: UUID
- Changes: JSON (before/after)
- Timestamp: timestamp
- IP Address: string

### Collaboration Service

**Comment** (Aggregate Root)
- ID: UUID
- Tenant ID: UUID
- Contract ID: UUID
- Clause ID: UUID (optional)
- Parent Comment ID: UUID (optional, for threading)
- Author ID: UUID
- Text: string (markdown)
- Type: GENERAL | LEGAL_REVIEW | COMMERCIAL_REVIEW | TECHNICAL
- Created/Updated timestamps
- Is Resolved: boolean

**Review** (Aggregate Root)
- ID: UUID
- Tenant ID: UUID
- Contract ID: UUID
- Reviewer ID: UUID
- Status: PENDING | IN_PROGRESS | APPROVED | REJECTED | CHANGES_REQUESTED
- Due Date: timestamp
- Completed At: timestamp (optional)
- Comments: list[CommentReference]
- Decision: string (optional)

**Workflow** (Aggregate Root)
- ID: UUID
- Tenant ID: UUID
- Contract ID: UUID
- Type: LEGAL_REVIEW | COMMERCIAL_REVIEW | FINAL_APPROVAL
- Status: DRAFT | IN_REVIEW | APPROVED | REJECTED
- Current Step: integer
- Steps: list[WorkflowStep]
- Created/Updated timestamps

**WorkflowStep** (Value Object)
- Order: integer
- Role: string
- Status: PENDING | IN_PROGRESS | APPROVED | REJECTED
- Assigned To: UUID (optional)
- Completed At: timestamp (optional)

### Export Service

**ContractDocument** (Aggregate Root)
- ID: UUID
- Tenant ID: UUID
- Contract ID: UUID
- Template: ASDEFCON_TEMPLATE
- Status: GENERATING | COMPLETED | FAILED
- Output URL: string (optional)
- Format: DOCX | PDF
- Version: integer
- Metadata: ExportMetadata
- Created At: timestamp

**ExportJob** (Entity)
- ID: UUID
- Contract Document ID: UUID
- Status: QUEUED | PROCESSING | COMPLETED | FAILED
- Progress: float (0-1)
- Error Message: string (optional)
- Started At: timestamp
- Completed At: timestamp (optional)

## Key Value Objects

### TenantId
- value: UUID

### DocumentMetadata
- Filename: string
- File Size: integer
- MIME Type: string
- Page Count: integer (optional)
- Upload Date: timestamp

### SecurityClassification
- Level: OFFICIAL | PROTECTED | SECRET | TOP_SECRET
- Caveats: list[string] (optional)

### ClauseCategory
- Type: MANDATORY | RECOMMENDED | OPTIONAL

### DependencyType
- Type: REQUIRES | CONFLICTS_WITH | SUPERSEDES | RECOMMENDS

## Bounded Contexts

Each service represents a bounded context with its own ubiquitous language:

- **Document Context**: FPS, OCD, Requirements, Deliverables, Analysis
- **Clause Context**: Clauses, Dependencies, Templates, Recommendations
- **Compliance Context**: Rules, Validations, Audit Trails
- **Collaboration Context**: Comments, Reviews, Workflows, Approvals
- **Export Context**: Generation, Templates, Output Documents

## Cross-Service References

Services reference entities in other contexts by ID only:

```python
# Compliance Service references Contract and Clauses
class ValidationResult:
    contract_id: UUID  # Reference to Contract (not owned)
    clause_id: UUID    # Reference to Clause (not owned)
    # Own domain logic for validation
```

## Invariants

### Document Service
- Document must have valid security classification
- Analysis only on documents with status UPLOADED
- Requirements must reference valid document

### Clause Service
- Clause dependencies must not create cycles
- MANDATORY clauses cannot be removed
- Template versions are immutable once published

### Compliance Service
- All mutations must create audit trail entry
- Rules must have valid condition syntax
- ERROR-level failures block contract approval

### Collaboration Service
- Reviews must have due date
- Comments can only be resolved by author or reviewer
- Workflow steps must be sequential

### Export Service
- Export only on contracts with all validations passed
- Template version must match clause template version
- Generated documents are immutable (version controlled)

## Aggregates and Consistency Boundaries

**Aggregate Roots** (transactional boundaries):
- Document (with Requirements and Deliverables)
- Clause (with Dependencies)
- Rule (standalone)
- Comment (standalone, threading via references)
- Review (standalone)
- Workflow (with Steps)
- ContractDocument (with ExportJob)

Changes within an aggregate are atomic. Changes across aggregates use eventual consistency.

## Future Extensions

- **Contract Assembly**: New aggregate for assembled contracts
- **Version Control**: Document/Contract versioning
- **Notifications**: New entity for user notifications
- **Attachments**: Support for clause attachments
- **Templates**: Custom organization templates
