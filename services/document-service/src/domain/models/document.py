"""
Document aggregate root.

The Document is the central entity in the Document Service domain, representing
a source document (FPS, OCD, etc.) used in contract assembly. It manages its
child entities (Requirements and Deliverables) and enforces business invariants.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID

from asdefcon_shared.domain import (
    AggregateRoot,
    InvalidStateTransition,
    InvariantViolation,
    TenantId,
    ValidationError,
)
from asdefcon_shared.logging import get_logger

from .deliverable import Deliverable
from .requirement import Requirement
from .value_objects import (
    DeliverableType,
    DocumentId,
    DocumentMetadata,
    DocumentStatus,
    DocumentType,
    RequirementCategory,
    RequirementPriority,
    SecurityClassification,
)

logger = get_logger(__name__)


@dataclass
class AnalysisResult:
    """
    Value object containing results of AI document analysis.

    Attributes:
        contract_type: Identified type of contract (e.g., "Fixed Price", "Cost Plus")
        complexity_score: Complexity rating from 0.0 (simple) to 1.0 (complex)
        key_requirements: Summary of key requirements identified
        recommended_clause_ids: IDs of recommended contract clauses
        risk_factors: Identified risk factors
        summary: Executive summary of the analysis
        analyzed_at: When the analysis was performed
    """

    contract_type: str
    complexity_score: float
    key_requirements: list[str]
    recommended_clause_ids: list[UUID]
    risk_factors: list[str]
    summary: str
    analyzed_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self) -> None:
        """Validate analysis result."""
        if not 0.0 <= self.complexity_score <= 1.0:
            raise ValidationError(
                "Complexity score must be between 0.0 and 1.0",
                {"score": self.complexity_score},
            )


@dataclass
class Document(AggregateRoot):
    """
    Aggregate root representing a source document.

    The Document manages the lifecycle of source documents used in contract assembly,
    including AI analysis, requirement extraction, and deliverable identification.

    Business Rules:
        - Documents can only be analyzed when in UPLOADED status
        - Security classification cannot be downgraded
        - Cannot delete if referenced by active contracts
        - Requirements and Deliverables are managed within the aggregate boundary

    Attributes:
        id: Unique identifier
        tenant_id: Tenant who owns this document
        type: Type of document (FPS, OCD, etc.)
        title: Document title
        file_url: URL to the stored file
        security_classification: Security classification level
        status: Current processing status
        metadata: File metadata (filename, size, etc.)
        requirements: Extracted requirements (managed)
        deliverables: Extracted deliverables (managed)
        analysis_result: Result of AI analysis (if analyzed)
        created_at: When the document was created
        updated_at: When the document was last updated
        version: Version for optimistic locking

    Example:
        ```python
        from uuid import uuid4
        from asdefcon_shared.domain import TenantId

        # Create a new document
        document = Document.create(
            tenant_id=TenantId(uuid4()),
            type=DocumentType.FPS,
            title="Functional Performance Specification - Project Alpha",
            file_url="s3://documents/fps-alpha.pdf",
            security_classification=SecurityClassification.PROTECTED,
            metadata=metadata,
        )

        # Analyze the document
        document.mark_analyzing()
        # ... perform AI analysis ...
        document.mark_analyzed(analysis_result)

        # Add requirements
        requirement = document.add_requirement(
            text="System shall support 1000 concurrent users",
            category=RequirementCategory.PERFORMANCE,
            priority=RequirementPriority.HIGH,
            extracted_from="Section 3.1",
        )
        ```
    """

    tenant_id: TenantId
    type: DocumentType
    title: str
    file_url: str
    security_classification: SecurityClassification
    status: DocumentStatus
    metadata: DocumentMetadata
    requirements: list[Requirement] = field(default_factory=list)
    deliverables: list[Deliverable] = field(default_factory=list)
    analysis_result: AnalysisResult | None = None

    def __post_init__(self) -> None:
        """Validate document on creation."""
        if not self.title or not self.title.strip():
            raise ValidationError("Document title cannot be empty")

        if not self.file_url:
            raise ValidationError("File URL cannot be empty")

    @classmethod
    def create(
        cls,
        *,
        tenant_id: TenantId,
        type: DocumentType,
        title: str,
        file_url: str,
        security_classification: SecurityClassification,
        metadata: DocumentMetadata,
    ) -> Document:
        """
        Factory method to create a new document.

        Args:
            tenant_id: Tenant who owns the document
            type: Document type
            title: Document title
            file_url: URL to stored file
            security_classification: Security classification
            metadata: File metadata

        Returns:
            New Document instance in UPLOADED status

        Example:
            ```python
            doc = Document.create(
                tenant_id=TenantId(uuid4()),
                type=DocumentType.FPS,
                title="FPS for Project Alpha",
                file_url="s3://...",
                security_classification=SecurityClassification.PROTECTED,
                metadata=metadata,
            )
            ```
        """
        logger.info(
            "document_creating",
            tenant_id=str(tenant_id),
            doc_type=type.value,
            title=title,
            classification=security_classification.value,
        )

        return cls(
            tenant_id=tenant_id,
            type=type,
            title=title,
            file_url=file_url,
            security_classification=security_classification,
            status=DocumentStatus.UPLOADED,
            metadata=metadata,
        )

    def mark_analyzing(self) -> None:
        """
        Transition document to ANALYZING status.

        Raises:
            InvalidStateTransition: If document is not in UPLOADED status

        Example:
            ```python
            if document.can_be_analyzed():
                document.mark_analyzing()
                # Trigger async AI analysis
            ```
        """
        if not self.status.can_transition_to(DocumentStatus.ANALYZING):
            raise InvalidStateTransition(
                f"Cannot transition from {self.status} to ANALYZING",
                {"current_status": self.status.value, "document_id": str(self.id)},
            )

        logger.info("document_analyzing_started", document_id=str(self.id))
        self.status = DocumentStatus.ANALYZING
        self._increment_version()

    def mark_analyzed(self, result: AnalysisResult) -> None:
        """
        Mark document as analyzed and store results.

        Args:
            result: Analysis result from AI service

        Raises:
            InvalidStateTransition: If document is not in ANALYZING status

        Example:
            ```python
            result = AnalysisResult(
                contract_type="Fixed Price",
                complexity_score=0.7,
                key_requirements=["req1", "req2"],
                recommended_clause_ids=[],
                risk_factors=["high complexity"],
                summary="Complex procurement contract",
            )
            document.mark_analyzed(result)
            ```
        """
        if not self.status.can_transition_to(DocumentStatus.ANALYZED):
            raise InvalidStateTransition(
                f"Cannot transition from {self.status} to ANALYZED",
                {"current_status": self.status.value, "document_id": str(self.id)},
            )

        logger.info(
            "document_analyzed",
            document_id=str(self.id),
            contract_type=result.contract_type,
            complexity_score=result.complexity_score,
            requirement_count=len(self.requirements),
            deliverable_count=len(self.deliverables),
        )

        self.status = DocumentStatus.ANALYZED
        self.analysis_result = result
        self._increment_version()

    def mark_failed(self, error_message: str) -> None:
        """
        Mark document analysis as failed.

        Args:
            error_message: Description of the failure

        Example:
            ```python
            try:
                # Attempt analysis
                pass
            except Exception as e:
                document.mark_failed(str(e))
            ```
        """
        logger.error(
            "document_analysis_failed",
            document_id=str(self.id),
            error=error_message,
        )
        self.status = DocumentStatus.FAILED
        self._increment_version()

    def add_requirement(
        self,
        *,
        text: str,
        category: RequirementCategory,
        priority: RequirementPriority,
        extracted_from: str,
    ) -> Requirement:
        """
        Add a requirement to this document.

        Args:
            text: Requirement text
            category: Requirement category
            priority: Priority level
            extracted_from: Source location reference

        Returns:
            Created Requirement entity

        Example:
            ```python
            req = document.add_requirement(
                text="System shall process requests within 2 seconds",
                category=RequirementCategory.PERFORMANCE,
                priority=RequirementPriority.HIGH,
                extracted_from="Section 3.2, Page 15",
            )
            ```
        """
        requirement = Requirement(
            document_id=self.id,
            text=text,
            category=category,
            priority=priority,
            extracted_from=extracted_from,
        )
        self.requirements.append(requirement)
        self._touch()

        logger.debug(
            "requirement_added",
            document_id=str(self.id),
            requirement_id=str(requirement.id),
            category=category.value,
            priority=priority.value,
        )

        return requirement

    def add_deliverable(
        self,
        *,
        name: str,
        description: str,
        due_date: datetime | None,
        type: DeliverableType,
    ) -> Deliverable:
        """
        Add a deliverable to this document.

        Args:
            name: Deliverable name
            description: Description
            due_date: Due date (optional)
            type: Deliverable type

        Returns:
            Created Deliverable entity

        Example:
            ```python
            from datetime import date

            deliverable = document.add_deliverable(
                name="Training Manual",
                description="Operator training documentation",
                due_date=date(2025, 12, 31),
                type=DeliverableType.DOCUMENT,
            )
            ```
        """
        from datetime import date

        deliverable = Deliverable(
            document_id=self.id,
            name=name,
            description=description,
            due_date=due_date.date() if isinstance(due_date, datetime) else due_date,
            type=type,
        )
        self.deliverables.append(deliverable)
        self._touch()

        logger.debug(
            "deliverable_added",
            document_id=str(self.id),
            deliverable_id=str(deliverable.id),
            deliverable_name=name,
            type=type.value,
        )

        return deliverable

    def upgrade_classification(
        self, new_classification: SecurityClassification
    ) -> None:
        """
        Upgrade security classification to a higher level.

        Downgrades are not permitted (business rule).

        Args:
            new_classification: New classification level

        Raises:
            InvariantViolation: If attempting to downgrade

        Example:
            ```python
            # Upgrade from PROTECTED to SECRET
            document.upgrade_classification(SecurityClassification.SECRET)

            # This would raise an exception:
            # document.upgrade_classification(SecurityClassification.OFFICIAL)
            ```
        """
        if new_classification.is_higher_than(self.security_classification):
            logger.warning(
                "document_classification_upgraded",
                document_id=str(self.id),
                old_classification=self.security_classification.value,
                new_classification=new_classification.value,
            )
            self.security_classification = new_classification
            self._increment_version()
        elif new_classification == self.security_classification:
            # No change needed
            pass
        else:
            raise InvariantViolation(
                "Cannot downgrade security classification",
                {
                    "current": self.security_classification.value,
                    "attempted": new_classification.value,
                },
            )

    def can_be_analyzed(self) -> bool:
        """
        Check if document is ready for analysis.

        Returns:
            True if document can be analyzed

        Example:
            ```python
            if document.can_be_analyzed():
                await analyze_document_use_case.execute(document.id)
            ```
        """
        return self.status == DocumentStatus.UPLOADED

    def is_analyzed(self) -> bool:
        """Check if document has been successfully analyzed."""
        return self.status == DocumentStatus.ANALYZED

    def is_failed(self) -> bool:
        """Check if document analysis failed."""
        return self.status == DocumentStatus.FAILED

    def get_critical_requirements(self) -> list[Requirement]:
        """
        Get all high-priority requirements.

        Returns:
            List of critical requirements

        Example:
            ```python
            critical_reqs = document.get_critical_requirements()
            for req in critical_reqs:
                # Handle critical requirement
                pass
            ```
        """
        return [req for req in self.requirements if req.is_critical()]

    def get_requirements_by_category(
        self, category: RequirementCategory
    ) -> list[Requirement]:
        """
        Get all requirements of a specific category.

        Args:
            category: Requirement category to filter by

        Returns:
            List of requirements in the category
        """
        return [req for req in self.requirements if req.category == category]
