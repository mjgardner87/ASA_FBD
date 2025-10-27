"""
Get Document Use Case.

Retrieves detailed information about a specific document.
"""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from asdefcon_shared.domain import EntityNotFound, TenantId
from asdefcon_shared.logging import get_logger
from domain import DocumentId
from domain.repositories import DocumentRepository

from ..dto import DocumentDetailDTO

logger = get_logger(__name__)


@dataclass
class GetDocumentQuery:
    """
    Query to retrieve a document.

    Attributes:
        document_id: ID of document to retrieve
        tenant_id: Tenant ID for authorization
    """

    document_id: UUID
    tenant_id: UUID


class GetDocumentUseCase:
    """
    Use case for retrieving detailed document information.

    Returns full document with all requirements, deliverables, and analysis results.

    Example:
        ```python
        use_case = GetDocumentUseCase(document_repo=repo)

        query = GetDocumentQuery(
            document_id=doc_id,
            tenant_id=tenant_id,
        )

        result = await use_case.execute(query)
        print(f"Document: {result.document.title}")
        print(f"Requirements: {len(result.requirements)}")
        print(f"Deliverables: {len(result.deliverables)}")
        ```
    """

    def __init__(self, *, document_repo: DocumentRepository) -> None:
        """
        Initialize the use case.

        Args:
            document_repo: Repository for document retrieval
        """
        self._document_repo = document_repo

    async def execute(self, query: GetDocumentQuery) -> DocumentDetailDTO:
        """
        Execute the get document use case.

        Args:
            query: Document query

        Returns:
            Detailed document DTO with all child entities

        Raises:
            EntityNotFound: If document not found or not accessible

        Example:
            ```python
            result = await use_case.execute(query)

            # Access document details
            doc = result.document
            reqs = result.requirements
            dlvs = result.deliverables
            analysis = result.analysis  # May be None if not analyzed
            ```
        """
        tenant_id = TenantId(query.tenant_id)
        doc_id = DocumentId(query.document_id)

        logger.debug("get_document", document_id=str(doc_id), tenant_id=str(tenant_id))

        # Retrieve document with tenant isolation
        document = await self._document_repo.find_by_id(doc_id, tenant_id)
        if not document:
            raise EntityNotFound(
                "Document not found",
                {"document_id": str(doc_id), "tenant_id": str(tenant_id)},
            )

        logger.info(
            "document_retrieved",
            document_id=str(doc_id),
            status=document.status.value,
            requirement_count=len(document.requirements),
            deliverable_count=len(document.deliverables),
        )

        return DocumentDetailDTO.from_domain(document)
