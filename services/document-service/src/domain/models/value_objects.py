"""
Domain value objects for the Document Service.

Value objects are immutable objects that are defined by their attributes
rather than a unique identity. They represent concepts like DocumentId,
DocumentType, and SecurityClassification.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import ClassVar
from uuid import UUID

from asdefcon_shared.domain import ValidationError, ValueObject


@dataclass(frozen=True)
class DocumentId(ValueObject):
    """
    Unique identifier for a document.

    Attributes:
        value: UUID representing the document

    Example:
        ```python
        from uuid import uuid4

        doc_id = DocumentId(uuid4())
        str(doc_id)  # Returns UUID string representation
        ```
    """

    value: UUID

    def __post_init__(self) -> None:
        """Validate the document ID."""
        if not isinstance(self.value, UUID):
            raise ValidationError(
                "DocumentId must be a UUID",
                {"provided_type": type(self.value).__name__},
            )

    def __str__(self) -> str:
        return str(self.value)


class DocumentType(str, Enum):
    """
    Type of source document used in contract assembly.

    Attributes:
        FPS: Functional and Performance Specification
        OCD: Operational Concept Document
        TECHNICAL_SPEC: Technical specification documents
        ILS_PLAN: Integrated Logistic Support Plan
        OTHER: Other supporting documents
    """

    FPS = "FPS"
    OCD = "OCD"
    TECHNICAL_SPEC = "TECHNICAL_SPEC"
    ILS_PLAN = "ILS_PLAN"
    OTHER = "OTHER"

    def __str__(self) -> str:
        return self.value


class DocumentStatus(str, Enum):
    """
    Processing status of a document.

    State transitions:
        UPLOADED → ANALYZING → ANALYZED
        UPLOADED → FAILED
        ANALYZING → FAILED

    Attributes:
        UPLOADED: Document uploaded, ready for analysis
        ANALYZING: AI analysis in progress
        ANALYZED: Analysis completed successfully
        FAILED: Analysis or processing failed
    """

    UPLOADED = "UPLOADED"
    ANALYZING = "ANALYZING"
    ANALYZED = "ANALYZED"
    FAILED = "FAILED"

    def __str__(self) -> str:
        return self.value

    def can_transition_to(self, new_status: DocumentStatus) -> bool:
        """
        Check if transition to new status is valid.

        Args:
            new_status: Target status

        Returns:
            True if transition is allowed, False otherwise

        Example:
            ```python
            current = DocumentStatus.UPLOADED
            current.can_transition_to(DocumentStatus.ANALYZING)  # True
            current.can_transition_to(DocumentStatus.ANALYZED)   # False
            ```
        """
        valid_transitions: dict[DocumentStatus, list[DocumentStatus]] = {
            DocumentStatus.UPLOADED: [DocumentStatus.ANALYZING, DocumentStatus.FAILED],
            DocumentStatus.ANALYZING: [DocumentStatus.ANALYZED, DocumentStatus.FAILED],
            DocumentStatus.ANALYZED: [],  # Terminal state
            DocumentStatus.FAILED: [],  # Terminal state
        }
        return new_status in valid_transitions.get(self, [])


class SecurityClassification(str, Enum):
    """
    Australian Defence security classification levels.

    Attributes:
        OFFICIAL: Standard government information
        PROTECTED: Sensitive personal or government information
        SECRET: Highly sensitive information requiring protection
        TOP_SECRET: Extremely sensitive information, highest classification
    """

    OFFICIAL = "OFFICIAL"
    PROTECTED = "PROTECTED"
    SECRET = "SECRET"
    TOP_SECRET = "TOP_SECRET"

    # Security level hierarchy (higher number = more sensitive)
    _LEVELS: ClassVar[dict[str, int]] = {
        "OFFICIAL": 0,
        "PROTECTED": 1,
        "SECRET": 2,
        "TOP_SECRET": 3,
    }

    def __str__(self) -> str:
        return self.value

    @property
    def level(self) -> int:
        """Get numeric security level (0-3, higher is more sensitive)."""
        return self._LEVELS[self.value]

    def is_higher_than(self, other: SecurityClassification) -> bool:
        """
        Check if this classification is higher than another.

        Args:
            other: Classification to compare against

        Returns:
            True if this classification is more sensitive

        Example:
            ```python
            secret = SecurityClassification.SECRET
            protected = SecurityClassification.PROTECTED
            secret.is_higher_than(protected)  # True
            ```
        """
        return self.level > other.level

    def can_downgrade_to(self, target: SecurityClassification) -> bool:
        """
        Check if downgrading to target classification is allowed.

        Security classifications cannot be downgraded (business rule).

        Args:
            target: Target classification

        Returns:
            False (downgrades not permitted)
        """
        return False  # Never allow downgrades in Defence context


@dataclass(frozen=True)
class DocumentMetadata(ValueObject):
    """
    Metadata about an uploaded document file.

    Attributes:
        filename: Original filename
        file_size: Size in bytes
        mime_type: MIME type (e.g., application/pdf)
        page_count: Number of pages (if applicable)
        uploaded_by: User ID who uploaded the document

    Example:
        ```python
        from uuid import uuid4

        metadata = DocumentMetadata(
            filename="FPS-2024-001.pdf",
            file_size=1024000,
            mime_type="application/pdf",
            page_count=42,
            uploaded_by=uuid4(),
        )
        ```
    """

    filename: str
    file_size: int
    mime_type: str
    page_count: int | None
    uploaded_by: UUID

    def __post_init__(self) -> None:
        """Validate metadata."""
        if self.file_size <= 0:
            raise ValidationError("File size must be positive", {"file_size": self.file_size})

        if not self.filename:
            raise ValidationError("Filename cannot be empty")

        if not self.mime_type:
            raise ValidationError("MIME type cannot be empty")


class RequirementCategory(str, Enum):
    """
    Category of requirement extracted from a document.

    Attributes:
        FUNCTIONAL: Functional requirements (what the system must do)
        PERFORMANCE: Performance requirements (how well it must perform)
        TECHNICAL: Technical specifications and constraints
        OPERATIONAL: Operational requirements and usage
        COMPLIANCE: Compliance and regulatory requirements
    """

    FUNCTIONAL = "FUNCTIONAL"
    PERFORMANCE = "PERFORMANCE"
    TECHNICAL = "TECHNICAL"
    OPERATIONAL = "OPERATIONAL"
    COMPLIANCE = "COMPLIANCE"

    def __str__(self) -> str:
        return self.value


class RequirementPriority(str, Enum):
    """
    Priority level of a requirement.

    Attributes:
        HIGH: Critical requirement, must be addressed
        MEDIUM: Important requirement, should be addressed
        LOW: Nice-to-have requirement, can be deferred
    """

    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"

    def __str__(self) -> str:
        return self.value


class DeliverableType(str, Enum):
    """
    Type of deliverable extracted from a document.

    Attributes:
        HARDWARE: Physical hardware deliverable
        SOFTWARE: Software or firmware deliverable
        DOCUMENT: Documentation deliverable
        SERVICE: Service or support deliverable
        TRAINING: Training or education deliverable
    """

    HARDWARE = "HARDWARE"
    SOFTWARE = "SOFTWARE"
    DOCUMENT = "DOCUMENT"
    SERVICE = "SERVICE"
    TRAINING = "TRAINING"

    def __str__(self) -> str:
        return self.value
