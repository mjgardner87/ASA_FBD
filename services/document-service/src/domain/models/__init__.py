"""Domain models for the Document Service."""

from .deliverable import Deliverable
from .document import AnalysisResult, Document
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

__all__ = [
    # Aggregate Root
    "Document",
    # Entities
    "Requirement",
    "Deliverable",
    # Value Objects
    "DocumentId",
    "DocumentType",
    "DocumentStatus",
    "SecurityClassification",
    "DocumentMetadata",
    "RequirementCategory",
    "RequirementPriority",
    "DeliverableType",
    "AnalysisResult",
]
