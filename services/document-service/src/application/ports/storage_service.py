"""
Storage service port interface.

Defines the contract for file storage operations.
Concrete implementations (like S3StorageService) are provided by the infrastructure layer.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass
class UploadedFile:
    """
    Result of a file upload operation.

    Attributes:
        url: Public or signed URL to access the file
        key: Storage key/path
        size: File size in bytes
        content_type: MIME type of the file
    """

    url: str
    key: str
    size: int
    content_type: str


class StorageService(Protocol):
    """
    Port interface for file storage service.

    This defines what the application layer needs from a storage service
    without depending on a specific implementation (S3, Azure Blob, etc.).

    Example:
        ```python
        # Application layer depends on this interface
        class UploadDocumentUseCase:
            def __init__(self, storage: StorageService):
                self._storage = storage

            async def execute(self, file_content: bytes, filename: str):
                uploaded = await self._storage.upload(
                    content=file_content,
                    key=f"documents/{uuid4()}/{filename}",
                    content_type="application/pdf",
                )
                return uploaded.url

        # Infrastructure layer provides implementation
        storage = S3StorageService(bucket="documents")
        use_case = UploadDocumentUseCase(storage)
        ```
    """

    async def upload(
        self,
        *,
        content: bytes,
        key: str,
        content_type: str,
        metadata: dict[str, str] | None = None,
    ) -> UploadedFile:
        """
        Upload a file to storage.

        Args:
            content: File content as bytes
            key: Storage key/path (e.g., "documents/abc123/file.pdf")
            content_type: MIME type (e.g., "application/pdf")
            metadata: Optional metadata to store with the file

        Returns:
            Upload result with URL and metadata

        Raises:
            StorageError: If upload fails

        Example:
            ```python
            result = await storage.upload(
                content=pdf_bytes,
                key=f"documents/{tenant_id}/{doc_id}/file.pdf",
                content_type="application/pdf",
                metadata={
                    "tenant_id": str(tenant_id),
                    "document_id": str(doc_id),
                    "classification": "PROTECTED",
                },
            )
            file_url = result.url
            ```
        """
        ...

    async def download(self, *, key: str) -> bytes:
        """
        Download a file from storage.

        Args:
            key: Storage key/path

        Returns:
            File content as bytes

        Raises:
            StorageError: If download fails or file not found

        Example:
            ```python
            content = await storage.download(key="documents/abc123/file.pdf")
            text = content.decode("utf-8")
            ```
        """
        ...

    async def delete(self, *, key: str) -> bool:
        """
        Delete a file from storage.

        Args:
            key: Storage key/path

        Returns:
            True if deleted, False if file didn't exist

        Raises:
            StorageError: If delete operation fails

        Example:
            ```python
            deleted = await storage.delete(key="documents/abc123/file.pdf")
            if deleted:
                logger.info("file_deleted")
            ```
        """
        ...

    async def get_download_url(
        self,
        *,
        key: str,
        expires_in: int = 3600,
    ) -> str:
        """
        Generate a temporary signed URL for downloading a file.

        Args:
            key: Storage key/path
            expires_in: URL expiration time in seconds (default 1 hour)

        Returns:
            Signed URL for temporary access

        Raises:
            StorageError: If URL generation fails

        Example:
            ```python
            # Generate 5-minute download link
            url = await storage.get_download_url(
                key="documents/abc123/file.pdf",
                expires_in=300,
            )
            # Return URL to client for direct download
            ```
        """
        ...

    async def extract_text(self, *, key: str) -> str:
        """
        Extract text content from a document.

        Handles PDF, Word, and other document formats.

        Args:
            key: Storage key/path

        Returns:
            Extracted text content

        Raises:
            StorageError: If extraction fails

        Example:
            ```python
            text = await storage.extract_text(
                key="documents/abc123/fps.pdf"
            )
            # Use text for AI analysis
            result = await ai_service.analyze_document(content=text, ...)
            ```
        """
        ...
