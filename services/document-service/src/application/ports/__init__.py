"""Port interfaces for external services (hexagonal architecture)."""

from .ai_service import AIService, AIAnalysisResult
from .storage_service import StorageService, UploadedFile

__all__ = [
    "AIService",
    "AIAnalysisResult",
    "StorageService",
    "UploadedFile",
]
