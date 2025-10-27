"""
Document Service Domain Layer.

Contains pure business logic with no infrastructure dependencies.
"""

from .models import (
    AnalysisResult,
    Deliverable,
    DeliverableType,
    Document,
    DocumentId,
    DocumentMetadata,
    DocumentStatus,
    DocumentType,
    Requirement,
    RequirementCategory,
    RequirementPriority,
    SecurityClassification,
)
from .repositories import DocumentRepository

__all__ = [
    # Models
    "Document",
    "Requirement",
    "Deliverable",
    "AnalysisResult",
    # Value Objects
    "DocumentId",
    "DocumentType",
    "DocumentStatus",
    "SecurityClassification",
    "DocumentMetadata",
    "RequirementCategory",
    "RequirementPriority",
    "DeliverableType",
    # Repositories
    "DocumentRepository",
]
