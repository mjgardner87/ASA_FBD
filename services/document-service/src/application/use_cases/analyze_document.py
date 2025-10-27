"""
Analyze Document Use Case.

Handles AI-powered analysis of uploaded documents to extract requirements,
deliverables, and generate recommendations.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from asdefcon_shared.domain import EntityNotFound, InvalidStateTransition, TenantId
from asdefcon_shared.logging import get_logger, log_context
from domain import (
    AnalysisResult,
    DeliverableType,
    DocumentId,
    RequirementCategory,
    RequirementPriority,
)
from domain.repositories import DocumentRepository

from ..dto import AnalysisResultDTO
from ..ports import AIService, StorageService

logger = get_logger(__name__)


@dataclass
class AnalyzeDocumentCommand:
    """
    Command to analyze a document.

    Attributes:
        document_id: ID of document to analyze
        tenant_id: Tenant ID for authorization
    """

    document_id: UUID
    tenant_id: UUID


class AnalyzeDocumentUseCase:
    """
    Use case for analyzing a document with AI.

    Orchestrates:
    1. Retrieve document from database
    2. Download document content from storage
    3. Extract text content
    4. Perform AI analysis
    5. Extract requirements and deliverables
    6. Update document with results
    7. Persist changes

    Example:
        ```python
        use_case = AnalyzeDocumentUseCase(
            document_repo=repo,
            ai_service=ai,
            storage_service=storage,
        )

        command = AnalyzeDocumentCommand(
            document_id=doc_id,
            tenant_id=tenant_id,
        )

        result = await use_case.execute(command)
        logger.info("analysis_completed", requirement_count=len(result.requirements))
        ```
    """

    def __init__(
        self,
        *,
        document_repo: DocumentRepository,
        ai_service: AIService,
        storage_service: StorageService,
    ) -> None:
        """
        Initialize the use case.

        Args:
            document_repo: Repository for document persistence
            ai_service: AI service for document analysis
            storage_service: Service for file storage and text extraction
        """
        self._document_repo = document_repo
        self._ai_service = ai_service
        self._storage = storage_service

    async def execute(self, command: AnalyzeDocumentCommand) -> AnalysisResultDTO:
        """
        Execute the analyze document use case.

        Args:
            command: Analysis command

        Returns:
            Analysis result DTO

        Raises:
            EntityNotFound: If document not found
            InvalidStateTransition: If document not in correct state for analysis
            AIServiceError: If AI analysis fails
            StorageError: If text extraction fails

        Example:
            ```python
            result = await use_case.execute(command)

            # Result contains:
            # - Contract type classification
            # - Complexity score
            # - Extracted requirements
            # - Extracted deliverables
            # - Risk factors
            # - Recommended clauses
            ```
        """
        tenant_id = TenantId(command.tenant_id)
        doc_id = DocumentId(command.document_id)

        with log_context(
            operation="analyze_document",
            document_id=str(doc_id),
            tenant_id=str(tenant_id),
        ):
            logger.info("analyze_document_started")

            # Retrieve document
            document = await self._document_repo.find_by_id(doc_id, tenant_id)
            if not document:
                raise EntityNotFound(
                    "Document not found",
                    {"document_id": str(doc_id), "tenant_id": str(tenant_id)},
                )

            # Validate document can be analyzed
            if not document.can_be_analyzed():
                raise InvalidStateTransition(
                    f"Cannot analyze document in {document.status} status",
                    {"current_status": document.status.value},
                )

            # Mark as analyzing
            document.mark_analyzing()
            await self._document_repo.save(document)
            logger.info("document_marked_analyzing")

            try:
                # Extract text from document
                logger.debug("extracting_text", file_url=document.file_url)
                # Extract storage key from URL
                storage_key = self._extract_storage_key(document.file_url)
                content = await self._storage.extract_text(key=storage_key)

                text_length = len(content)
                logger.info("text_extracted", text_length=text_length)

                if text_length == 0:
                    raise ValueError("Extracted text is empty")

                # Perform AI analysis
                logger.info(
                    "ai_analysis_starting",
                    document_type=document.type.value,
                    text_length=text_length,
                )
                start_time = datetime.now()

                ai_result = await self._ai_service.analyze_document(
                    content=content,
                    document_type=document.type,
                    title=document.title,
                )

                analysis_duration = (datetime.now() - start_time).total_seconds()
                logger.info(
                    "ai_analysis_completed",
                    duration_seconds=analysis_duration,
                    requirement_count=len(ai_result.requirements),
                    deliverable_count=len(ai_result.deliverables),
                )

                # Add requirements to document
                for req in ai_result.requirements:
                    try:
                        category = RequirementCategory(req.category)
                        priority = RequirementPriority(req.priority)

                        document.add_requirement(
                            text=req.text,
                            category=category,
                            priority=priority,
                            extracted_from=req.extracted_from,
                        )
                    except Exception as e:
                        logger.warning(
                            "requirement_extraction_failed",
                            error=str(e),
                            requirement_text=req.text[:100],
                        )
                        continue

                # Add deliverables to document
                for dlv in ai_result.deliverables:
                    try:
                        dlv_type = DeliverableType(dlv.type)

                        # Parse due date if provided
                        # TODO: Implement date parsing from dlv.due_date_text
                        due_date = None

                        document.add_deliverable(
                            name=dlv.name,
                            description=dlv.description,
                            due_date=due_date,
                            type=dlv_type,
                        )
                    except Exception as e:
                        logger.warning(
                            "deliverable_extraction_failed",
                            error=str(e),
                            deliverable_name=dlv.name,
                        )
                        continue

                # Create analysis result
                analysis_result = AnalysisResult(
                    contract_type=ai_result.contract_type,
                    complexity_score=ai_result.complexity_score,
                    key_requirements=ai_result.key_requirements,
                    recommended_clause_ids=ai_result.recommended_clause_ids,
                    risk_factors=ai_result.risk_factors,
                    summary=ai_result.summary,
                )

                # Mark document as analyzed
                document.mark_analyzed(analysis_result)

                # Persist changes
                await self._document_repo.save(document)

                logger.info(
                    "analyze_document_completed",
                    contract_type=analysis_result.contract_type,
                    complexity_score=analysis_result.complexity_score,
                    final_requirement_count=len(document.requirements),
                    final_deliverable_count=len(document.deliverables),
                )

                return AnalysisResultDTO.from_domain(document)

            except Exception as e:
                # Mark document as failed
                logger.error(
                    "analyze_document_failed",
                    error=str(e),
                    error_type=type(e).__name__,
                    exc_info=True,
                )
                document.mark_failed(str(e))
                await self._document_repo.save(document)
                raise

    def _extract_storage_key(self, file_url: str) -> str:
        """
        Extract storage key from file URL.

        Args:
            file_url: Full URL to the file

        Returns:
            Storage key (e.g., "documents/tenant-id/doc-id/file.pdf")

        Example:
            ```python
            url = "https://s3.amazonaws.com/bucket/documents/abc/def/file.pdf"
            key = self._extract_storage_key(url)
            # Returns: "documents/abc/def/file.pdf"
            ```
        """
        # Simple implementation - assumes URL ends with the key
        # In production, this should handle various URL formats
        if "/documents/" in file_url:
            return file_url.split("/documents/", 1)[1]

        # If URL format is unknown, try to extract from path
        from urllib.parse import urlparse

        parsed = urlparse(file_url)
        # Remove leading slash
        return parsed.path.lstrip("/")
