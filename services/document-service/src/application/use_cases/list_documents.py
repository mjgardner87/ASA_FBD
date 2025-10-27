"""
List Documents Use Case.

Retrieves a paginated list of documents for a tenant.
"""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from asdefcon_shared.domain import TenantId
from asdefcon_shared.logging import get_logger
from domain import DocumentStatus, DocumentType
from domain.repositories import DocumentRepository

from ..dto import DocumentDTO

logger = get_logger(__name__)


@dataclass
class ListDocumentsQuery:
    """
    Query to list documents for a tenant.

    Attributes:
        tenant_id: Tenant ID
        status: Filter by status (optional)
        type: Filter by document type (optional)
        limit: Maximum number of results (default 100)
        offset: Number of results to skip (default 0)
    """

    tenant_id: UUID
    status: str | None = None
    type: str | None = None
    limit: int = 100
    offset: int = 0


@dataclass
class ListDocumentsResult:
    """
    Result of list documents query.

    Attributes:
        documents: List of document DTOs
        total: Total number of documents (for pagination)
        limit: Limit used
        offset: Offset used
    """

    documents: list[DocumentDTO]
    total: int
    limit: int
    offset: int


class ListDocumentsUseCase:
    """
    Use case for listing documents with filtering and pagination.

    Example:
        ```python
        use_case = ListDocumentsUseCase(document_repo=repo)

        # List all documents for tenant
        query = ListDocumentsQuery(tenant_id=tenant_id, limit=20, offset=0)
        result = await use_case.execute(query)

        # List only FPS documents
        query = ListDocumentsQuery(tenant_id=tenant_id, type="FPS")
        result = await use_case.execute(query)

        # List only uploaded documents ready for analysis
        query = ListDocumentsQuery(tenant_id=tenant_id, status="UPLOADED")
        result = await use_case.execute(query)
        ```
    """

    def __init__(self, *, document_repo: DocumentRepository) -> None:
        """
        Initialize the use case.

        Args:
            document_repo: Repository for document retrieval
        """
        self._document_repo = document_repo

    async def execute(self, query: ListDocumentsQuery) -> ListDocumentsResult:
        """
        Execute the list documents use case.

        Args:
            query: List query with filters and pagination

        Returns:
            List of documents with pagination metadata

        Example:
            ```python
            result = await use_case.execute(query)

            for doc in result.documents:
                print(f"{doc.title} - {doc.status}")

            # Calculate pages
            total_pages = (result.total + result.limit - 1) // result.limit
            current_page = result.offset // result.limit + 1
            ```
        """
        tenant_id = TenantId(query.tenant_id)

        logger.debug(
            "list_documents",
            tenant_id=str(tenant_id),
            status_filter=query.status,
            type_filter=query.type,
            limit=query.limit,
            offset=query.offset,
        )

        # Apply filters
        if query.status and query.type:
            # Both filters
            status = DocumentStatus(query.status)
            doc_type = DocumentType(query.type)

            # Get filtered documents
            # Note: Repository doesn't support combined filters yet
            # For now, get by status and filter by type in memory
            all_docs = await self._document_repo.find_by_status(
                tenant_id,
                status,
                limit=query.limit * 2,  # Get more to ensure enough after filtering
                offset=query.offset,
            )
            documents = [doc for doc in all_docs if doc.type == doc_type][: query.limit]

        elif query.status:
            # Status filter only
            status = DocumentStatus(query.status)
            documents = await self._document_repo.find_by_status(
                tenant_id,
                status,
                limit=query.limit,
                offset=query.offset,
            )

        elif query.type:
            # Type filter only
            doc_type = DocumentType(query.type)
            documents = await self._document_repo.find_by_type(
                tenant_id,
                doc_type,
                limit=query.limit,
                offset=query.offset,
            )

        else:
            # No filters
            documents = await self._document_repo.find_by_tenant(
                tenant_id,
                limit=query.limit,
                offset=query.offset,
            )

        # Get total count
        total = await self._document_repo.count_by_tenant(tenant_id)

        logger.info(
            "documents_listed",
            tenant_id=str(tenant_id),
            result_count=len(documents),
            total_count=total,
        )

        # Convert to DTOs
        document_dtos = [DocumentDTO.from_domain(doc) for doc in documents]

        return ListDocumentsResult(
            documents=document_dtos,
            total=total,
            limit=query.limit,
            offset=query.offset,
        )
