"""
Data Transfer Objects for crossing layer boundaries.

DTOs are simple data containers that decouple the domain model from
the presentation layer. They prevent leaking domain complexity to clients.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from uuid import UUID

from domain import (
    AnalysisResult,
    Deliverable,
    DeliverableType,
    Document,
    DocumentMetadata,
    DocumentStatus,
    DocumentType,
    Requirement,
    RequirementCategory,
    RequirementPriority,
    SecurityClassification,
)


@dataclass
class DocumentDTO:
    """
    Data transfer object for Document aggregate.

    Used to transfer document data across layer boundaries without exposing
    the full domain model.

    Attributes:
        id: Document ID
        tenant_id: Tenant ID
        type: Document type
        title: Document title
        file_url: URL to stored file
        security_classification: Security level
        status: Processing status
        filename: Original filename
        file_size: File size in bytes
        created_at: Creation timestamp
        updated_at: Last update timestamp
        requirement_count: Number of requirements
        deliverable_count: Number of deliverables
    """

    id: str
    tenant_id: str
    type: str
    title: str
    file_url: str
    security_classification: str
    status: str
    filename: str
    file_size: int
    created_at: datetime
    updated_at: datetime
    requirement_count: int
    deliverable_count: int

    @classmethod
    def from_domain(cls, document: Document) -> DocumentDTO:
        """
        Convert domain model to DTO.

        Args:
            document: Domain document entity

        Returns:
            Document DTO

        Example:
            ```python
            dto = DocumentDTO.from_domain(document)
            return dto  # Safe to serialize/return to API
            ```
        """
        return cls(
            id=str(document.id),
            tenant_id=str(document.tenant_id),
            type=document.type.value,
            title=document.title,
            file_url=document.file_url,
            security_classification=document.security_classification.value,
            status=document.status.value,
            filename=document.metadata.filename,
            file_size=document.metadata.file_size,
            created_at=document.created_at,
            updated_at=document.updated_at,
            requirement_count=len(document.requirements),
            deliverable_count=len(document.deliverables),
        )


@dataclass
class RequirementDTO:
    """
    Data transfer object for Requirement entity.

    Attributes:
        id: Requirement ID
        document_id: Parent document ID
        text: Requirement text
        category: Requirement category
        priority: Priority level
        extracted_from: Source location
        created_at: Creation timestamp
    """

    id: str
    document_id: str
    text: str
    category: str
    priority: str
    extracted_from: str
    created_at: datetime

    @classmethod
    def from_domain(cls, requirement: Requirement) -> RequirementDTO:
        """Convert domain Requirement to DTO."""
        return cls(
            id=str(requirement.id),
            document_id=str(requirement.document_id),
            text=requirement.text,
            category=requirement.category.value,
            priority=requirement.priority.value,
            extracted_from=requirement.extracted_from,
            created_at=requirement.created_at,
        )


@dataclass
class DeliverableDTO:
    """
    Data transfer object for Deliverable entity.

    Attributes:
        id: Deliverable ID
        document_id: Parent document ID
        name: Deliverable name
        description: Description
        due_date: Due date (optional)
        type: Deliverable type
        created_at: Creation timestamp
    """

    id: str
    document_id: str
    name: str
    description: str
    due_date: date | None
    type: str
    created_at: datetime

    @classmethod
    def from_domain(cls, deliverable: Deliverable) -> DeliverableDTO:
        """Convert domain Deliverable to DTO."""
        return cls(
            id=str(deliverable.id),
            document_id=str(deliverable.document_id),
            name=deliverable.name,
            description=deliverable.description,
            due_date=deliverable.due_date,
            type=deliverable.type.value,
            created_at=deliverable.created_at,
        )


@dataclass
class AnalysisResultDTO:
    """
    Data transfer object for analysis results.

    Attributes:
        document_id: Document that was analyzed
        contract_type: Identified contract type
        complexity_score: Complexity score (0-1)
        key_requirements: Summary of key requirements
        recommended_clause_ids: Recommended clause IDs
        risk_factors: Identified risks
        summary: Analysis summary
        analyzed_at: When analysis was performed
        requirements: Extracted requirements
        deliverables: Extracted deliverables
    """

    document_id: str
    contract_type: str
    complexity_score: float
    key_requirements: list[str]
    recommended_clause_ids: list[str]
    risk_factors: list[str]
    summary: str
    analyzed_at: datetime
    requirements: list[RequirementDTO]
    deliverables: list[DeliverableDTO]

    @classmethod
    def from_domain(cls, document: Document) -> AnalysisResultDTO:
        """
        Convert domain analysis result to DTO.

        Args:
            document: Analyzed document

        Returns:
            Analysis result DTO

        Raises:
            ValueError: If document has not been analyzed
        """
        if not document.analysis_result:
            raise ValueError("Document has not been analyzed")

        return cls(
            document_id=str(document.id),
            contract_type=document.analysis_result.contract_type,
            complexity_score=document.analysis_result.complexity_score,
            key_requirements=document.analysis_result.key_requirements,
            recommended_clause_ids=[str(cid) for cid in document.analysis_result.recommended_clause_ids],
            risk_factors=document.analysis_result.risk_factors,
            summary=document.analysis_result.summary,
            analyzed_at=document.analysis_result.analyzed_at,
            requirements=[RequirementDTO.from_domain(req) for req in document.requirements],
            deliverables=[DeliverableDTO.from_domain(dlv) for dlv in document.deliverables],
        )


@dataclass
class DocumentDetailDTO:
    """
    Detailed document DTO with all requirements and deliverables.

    Used when clients need the full document with all child entities.

    Attributes:
        document: Core document information
        requirements: All requirements
        deliverables: All deliverables
        analysis: Analysis result (if available)
    """

    document: DocumentDTO
    requirements: list[RequirementDTO]
    deliverables: list[DeliverableDTO]
    analysis: AnalysisResultDTO | None

    @classmethod
    def from_domain(cls, document: Document) -> DocumentDetailDTO:
        """Convert domain Document to detailed DTO."""
        return cls(
            document=DocumentDTO.from_domain(document),
            requirements=[RequirementDTO.from_domain(req) for req in document.requirements],
            deliverables=[DeliverableDTO.from_domain(dlv) for dlv in document.deliverables],
            analysis=(
                AnalysisResultDTO.from_domain(document)
                if document.is_analyzed() and document.analysis_result
                else None
            ),
        )
