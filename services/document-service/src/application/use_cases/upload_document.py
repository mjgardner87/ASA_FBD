"""
Upload Document Use Case.

Handles uploading a new source document to the system.
"""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID, uuid4

from asdefcon_shared.domain import TenantId, UserId, ValidationError
from asdefcon_shared.logging import get_logger, log_context
from domain import (
    Document,
    DocumentMetadata,
    DocumentType,
    SecurityClassification,
)
from domain.repositories import DocumentRepository

from ..dto import DocumentDTO
from ..ports import StorageService, UploadedFile

logger = get_logger(__name__)


@dataclass
class UploadDocumentCommand:
    """
    Command to upload a new document.

    Attributes:
        tenant_id: Tenant uploading the document
        user_id: User uploading the document
        type: Type of document (FPS, OCD, etc.)
        title: Document title
        file_content: File content as bytes
        filename: Original filename
        content_type: MIME type
        security_classification: Security classification level
    """

    tenant_id: UUID
    user_id: UUID
    type: str
    title: str
    file_content: bytes
    filename: str
    content_type: str
    security_classification: str


class UploadDocumentUseCase:
    """
    Use case for uploading a new source document.

    Orchestrates:
    1. Validate document metadata
    2. Upload file to storage
    3. Create Document aggregate
    4. Persist to database

    Example:
        ```python
        use_case = UploadDocumentUseCase(
            document_repo=repo,
            storage_service=storage,
        )

        command = UploadDocumentCommand(
            tenant_id=tenant_id,
            user_id=user_id,
            type="FPS",
            title="Functional Performance Specification - Project Alpha",
            file_content=pdf_bytes,
            filename="fps-alpha.pdf",
            content_type="application/pdf",
            security_classification="PROTECTED",
        )

        result = await use_case.execute(command)
        ```
    """

    def __init__(
        self,
        *,
        document_repo: DocumentRepository,
        storage_service: StorageService,
    ) -> None:
        """
        Initialize the use case.

        Args:
            document_repo: Repository for document persistence
            storage_service: Service for file storage
        """
        self._document_repo = document_repo
        self._storage = storage_service

    async def execute(self, command: UploadDocumentCommand) -> DocumentDTO:
        """
        Execute the upload document use case.

        Args:
            command: Upload command with document details

        Returns:
            Created document DTO

        Raises:
            ValidationError: If document data is invalid
            StorageError: If file upload fails
            InfrastructureError: If database save fails

        Example:
            ```python
            result = await use_case.execute(command)
            logger.info("document_uploaded", document_id=result.id)
            ```
        """
        tenant_id = TenantId(command.tenant_id)
        user_id = UserId(command.user_id)

        with log_context(
            operation="upload_document",
            tenant_id=str(tenant_id),
            user_id=str(user_id),
            filename=command.filename,
        ):
            logger.info("upload_document_started")

            # Validate inputs
            try:
                doc_type = DocumentType(command.type)
                classification = SecurityClassification(command.security_classification)
            except ValueError as e:
                raise ValidationError(f"Invalid enum value: {e}")

            if len(command.file_content) == 0:
                raise ValidationError("File content cannot be empty")

            if len(command.file_content) > 100 * 1024 * 1024:  # 100MB limit
                raise ValidationError(
                    "File too large",
                    {"max_size_mb": 100, "actual_size_mb": len(command.file_content) / (1024 * 1024)},
                )

            # Generate storage key
            doc_id = uuid4()
            storage_key = f"documents/{tenant_id}/{doc_id}/{command.filename}"

            # Upload to storage
            logger.debug("uploading_to_storage", storage_key=storage_key)
            uploaded: UploadedFile = await self._storage.upload(
                content=command.file_content,
                key=storage_key,
                content_type=command.content_type,
                metadata={
                    "tenant_id": str(tenant_id),
                    "document_id": str(doc_id),
                    "classification": classification.value,
                    "uploaded_by": str(user_id),
                },
            )
            logger.info("file_uploaded", file_url=uploaded.url, file_size=uploaded.size)

            # Create document metadata
            metadata = DocumentMetadata(
                filename=command.filename,
                file_size=uploaded.size,
                mime_type=command.content_type,
                page_count=None,  # TODO: Extract page count from PDF
                uploaded_by=command.user_id,
            )

            # Create document aggregate
            document = Document.create(
                tenant_id=tenant_id,
                type=doc_type,
                title=command.title,
                file_url=uploaded.url,
                security_classification=classification,
                metadata=metadata,
            )

            # Manually set the ID to match the storage key
            object.__setattr__(document, "id", doc_id)

            # Persist to database
            logger.debug("saving_to_database", document_id=str(doc_id))
            await self._document_repo.save(document)

            logger.info(
                "upload_document_completed",
                document_id=str(doc_id),
                document_type=doc_type.value,
                file_size=uploaded.size,
            )

            return DocumentDTO.from_domain(document)
