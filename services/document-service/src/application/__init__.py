"""
Document Service Application Layer.

Contains use cases, DTOs, and port interfaces.
Orchestrates domain logic and coordinates with external services.
"""

from .dto import (
    AnalysisResultDTO,
    DeliverableDTO,
    DocumentDTO,
    DocumentDetailDTO,
    RequirementDTO,
)
from .ports import AIService, StorageService
from .use_cases import (
    AnalyzeDocumentCommand,
    AnalyzeDocumentUseCase,
    GetDocumentQuery,
    GetDocumentUseCase,
    ListDocumentsQuery,
    ListDocumentsResult,
    ListDocumentsUseCase,
    UploadDocumentCommand,
    UploadDocumentUseCase,
)

__all__ = [
    # DTOs
    "DocumentDTO",
    "RequirementDTO",
    "DeliverableDTO",
    "AnalysisResultDTO",
    "DocumentDetailDTO",
    # Ports
    "AIService",
    "StorageService",
    # Use Cases
    "UploadDocumentCommand",
    "UploadDocumentUseCase",
    "AnalyzeDocumentCommand",
    "AnalyzeDocumentUseCase",
    "GetDocumentQuery",
    "GetDocumentUseCase",
    "ListDocumentsQuery",
    "ListDocumentsResult",
    "ListDocumentsUseCase",
]
