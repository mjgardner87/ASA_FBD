"""
Document repository interface (Port).

Defines the contract for persisting and retrieving documents.
The actual implementation is provided by the infrastructure layer.
"""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from asdefcon_shared.domain import TenantId

from ..models import Document, DocumentId, DocumentStatus, DocumentType


class DocumentRepository(Protocol):
    """
    Abstract repository interface for Document aggregate.

    This is a Port in hexagonal architecture - it defines what the domain needs
    without depending on specific infrastructure implementations.

    The infrastructure layer provides concrete implementations (Adapters) like
    PostgresDocumentRepository.

    Example:
        ```python
        # Domain/Application layer depends on this interface
        class AnalyzeDocumentUseCase:
            def __init__(self, document_repo: DocumentRepository):
                self._repo = document_repo

            async def execute(self, doc_id: str, tenant_id: str):
                doc = await self._repo.find_by_id(
                    DocumentId(UUID(doc_id)),
                    TenantId(UUID(tenant_id))
                )
                # ... business logic ...
                await self._repo.save(doc)

        # Infrastructure layer provides the implementation
        repo = PostgresDocumentRepository(session)
        use_case = AnalyzeDocumentUseCase(repo)
        ```
    """

    async def save(self, document: Document) -> None:
        """
        Persist a document (create or update).

        Saves the document and all its child entities (requirements, deliverables)
        within a single transaction.

        Args:
            document: Document to save

        Raises:
            InfrastructureError: If save operation fails

        Example:
            ```python
            document = Document.create(...)
            await repository.save(document)
            ```
        """
        ...

    async def find_by_id(
        self, document_id: DocumentId, tenant_id: TenantId
    ) -> Document | None:
        """
        Find a document by ID within a tenant.

        Enforces tenant isolation - documents from other tenants are not returned.

        Args:
            document_id: Document identifier
            tenant_id: Tenant identifier

        Returns:
            Document if found and belongs to tenant, None otherwise

        Example:
            ```python
            doc = await repository.find_by_id(
                DocumentId(UUID("...")),
                TenantId(UUID("..."))
            )
            if doc:
                # Process document
                pass
            ```
        """
        ...

    async def find_by_tenant(
        self,
        tenant_id: TenantId,
        *,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Document]:
        """
        Find all documents for a tenant with pagination.

        Args:
            tenant_id: Tenant identifier
            limit: Maximum number of documents to return
            offset: Number of documents to skip

        Returns:
            List of documents, ordered by created_at descending

        Example:
            ```python
            # Get first page
            docs = await repository.find_by_tenant(tenant_id, limit=20, offset=0)

            # Get second page
            docs = await repository.find_by_tenant(tenant_id, limit=20, offset=20)
            ```
        """
        ...

    async def find_by_status(
        self,
        tenant_id: TenantId,
        status: DocumentStatus,
        *,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Document]:
        """
        Find documents by status within a tenant.

        Args:
            tenant_id: Tenant identifier
            status: Document status to filter by
            limit: Maximum number of documents to return
            offset: Number of documents to skip

        Returns:
            List of documents with the specified status

        Example:
            ```python
            # Find all uploaded documents ready for analysis
            uploaded_docs = await repository.find_by_status(
                tenant_id,
                DocumentStatus.UPLOADED,
            )
            ```
        """
        ...

    async def find_by_type(
        self,
        tenant_id: TenantId,
        doc_type: DocumentType,
        *,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Document]:
        """
        Find documents by type within a tenant.

        Args:
            tenant_id: Tenant identifier
            doc_type: Document type to filter by
            limit: Maximum number of documents to return
            offset: Number of documents to skip

        Returns:
            List of documents of the specified type

        Example:
            ```python
            # Find all FPS documents
            fps_docs = await repository.find_by_type(
                tenant_id,
                DocumentType.FPS,
            )
            ```
        """
        ...

    async def delete(self, document_id: DocumentId, tenant_id: TenantId) -> bool:
        """
        Delete a document.

        Cascades to delete all child entities (requirements, deliverables).

        Args:
            document_id: Document identifier
            tenant_id: Tenant identifier

        Returns:
            True if document was deleted, False if not found

        Raises:
            InvariantViolation: If document is referenced by active contracts

        Example:
            ```python
            deleted = await repository.delete(
                DocumentId(UUID("...")),
                TenantId(UUID("..."))
            )
            if deleted:
                logger.info("document_deleted")
            ```
        """
        ...

    async def count_by_tenant(self, tenant_id: TenantId) -> int:
        """
        Count total documents for a tenant.

        Args:
            tenant_id: Tenant identifier

        Returns:
            Total number of documents

        Example:
            ```python
            total = await repository.count_by_tenant(tenant_id)
            pages = (total + page_size - 1) // page_size
            ```
        """
        ...
