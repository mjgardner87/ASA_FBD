"""Use cases for the Document Service application layer."""

from .analyze_document import AnalyzeDocumentCommand, AnalyzeDocumentUseCase
from .get_document import GetDocumentQuery, GetDocumentUseCase
from .list_documents import (
    ListDocumentsQuery,
    ListDocumentsResult,
    ListDocumentsUseCase,
)
from .upload_document import UploadDocumentCommand, UploadDocumentUseCase

__all__ = [
    # Upload
    "UploadDocumentCommand",
    "UploadDocumentUseCase",
    # Analyze
    "AnalyzeDocumentCommand",
    "AnalyzeDocumentUseCase",
    # Get
    "GetDocumentQuery",
    "GetDocumentUseCase",
    # List
    "ListDocumentsQuery",
    "ListDocumentsResult",
    "ListDocumentsUseCase",
]
