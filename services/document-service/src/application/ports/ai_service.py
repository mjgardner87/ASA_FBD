"""
AI service port interface.

Defines the contract for AI-powered document analysis.
Concrete implementations (like AnthropicAIService) are provided by the infrastructure layer.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

from domain import DocumentType


@dataclass
class AIAnalysisResult:
    """
    Result of AI document analysis.

    Attributes:
        contract_type: Identified contract type (e.g., "Fixed Price", "Cost Plus")
        complexity_score: Complexity rating from 0.0 (simple) to 1.0 (complex)
        key_requirements: Summary of critical requirements
        recommended_clause_ids: IDs of recommended contract clauses
        risk_factors: Identified risk factors
        summary: Executive summary of the document
        requirements: Extracted requirements with categorization
        deliverables: Extracted deliverables with details
    """

    contract_type: str
    complexity_score: float
    key_requirements: list[str]
    recommended_clause_ids: list[UUID]
    risk_factors: list[str]
    summary: str
    requirements: list[ExtractedRequirement]
    deliverables: list[ExtractedDeliverable]


@dataclass
class ExtractedRequirement:
    """
    Requirement extracted by AI analysis.

    Attributes:
        text: Requirement text
        category: Category (FUNCTIONAL, PERFORMANCE, etc.)
        priority: Priority (HIGH, MEDIUM, LOW)
        extracted_from: Source location reference
        confidence: AI confidence score (0-1)
    """

    text: str
    category: str
    priority: str
    extracted_from: str
    confidence: float = 1.0


@dataclass
class ExtractedDeliverable:
    """
    Deliverable extracted by AI analysis.

    Attributes:
        name: Deliverable name
        description: Description
        type: Type (HARDWARE, SOFTWARE, DOCUMENT, SERVICE, TRAINING)
        due_date_text: Due date as text (if mentioned)
        confidence: AI confidence score (0-1)
    """

    name: str
    description: str
    type: str
    due_date_text: str | None = None
    confidence: float = 1.0


class AIService(Protocol):
    """
    Port interface for AI document analysis service.

    This defines what the application layer needs from an AI service
    without depending on a specific implementation (Anthropic, OpenAI, etc.).

    Example:
        ```python
        # Application layer depends on this interface
        class AnalyzeDocumentUseCase:
            def __init__(self, ai_service: AIService):
                self._ai_service = ai_service

            async def execute(self, document_id: str):
                # Use AI service through the interface
                content = await self._storage.download(doc.file_url)
                result = await self._ai_service.analyze_document(
                    content=content,
                    document_type=doc.type,
                )

        # Infrastructure layer provides implementation
        ai_service = AnthropicAIService(api_key=...)
        use_case = AnalyzeDocumentUseCase(ai_service)
        ```
    """

    async def analyze_document(
        self,
        *,
        content: str,
        document_type: DocumentType,
        title: str,
    ) -> AIAnalysisResult:
        """
        Analyze a document and extract structured information.

        Args:
            content: Full text content of the document
            document_type: Type of document (FPS, OCD, etc.)
            title: Document title for context

        Returns:
            Analysis result with requirements, deliverables, and recommendations

        Raises:
            AIServiceError: If analysis fails

        Example:
            ```python
            result = await ai_service.analyze_document(
                content=document_text,
                document_type=DocumentType.FPS,
                title="FPS for Project Alpha",
            )

            # Use results
            for req in result.requirements:
                document.add_requirement(
                    text=req.text,
                    category=RequirementCategory(req.category),
                    priority=RequirementPriority(req.priority),
                    extracted_from=req.extracted_from,
                )
            ```
        """
        ...

    async def classify_contract_type(self, *, content: str) -> str:
        """
        Classify the type of contract from document content.

        Args:
            content: Document text content

        Returns:
            Contract type classification (e.g., "Fixed Price", "Cost Plus")

        Example:
            ```python
            contract_type = await ai_service.classify_contract_type(
                content=document_text
            )
            # Returns: "Fixed Price Development Contract"
            ```
        """
        ...

    async def assess_complexity(self, *, content: str, document_type: DocumentType) -> float:
        """
        Assess document complexity for resource planning.

        Args:
            content: Document text content
            document_type: Type of document

        Returns:
            Complexity score from 0.0 (simple) to 1.0 (highly complex)

        Example:
            ```python
            complexity = await ai_service.assess_complexity(
                content=document_text,
                document_type=DocumentType.FPS,
            )
            if complexity > 0.7:
                # Flag for senior review
                pass
            ```
        """
        ...
