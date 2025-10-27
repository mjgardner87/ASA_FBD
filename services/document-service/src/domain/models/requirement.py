"""
Requirement entity within the Document aggregate.

A Requirement represents a specific need or constraint extracted from a source document.
"""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID, uuid4

from asdefcon_shared.domain import Entity

from .value_objects import RequirementCategory, RequirementPriority


@dataclass
class Requirement(Entity):
    """
    Entity representing a requirement extracted from a document.

    Requirements are part of the Document aggregate and represent functional,
    performance, technical, operational, or compliance needs identified in
    source documents like FPS or OCD.

    Attributes:
        id: Unique identifier
        document_id: ID of the parent document
        text: The requirement text
        category: Category of requirement (functional, performance, etc.)
        priority: Priority level (high, medium, low)
        extracted_from: Reference to where it was found (page, section)
        created_at: When the requirement was created
        updated_at: When the requirement was last updated

    Example:
        ```python
        requirement = Requirement(
            document_id=doc_id,
            text="The system shall process requests within 2 seconds",
            category=RequirementCategory.PERFORMANCE,
            priority=RequirementPriority.HIGH,
            extracted_from="Section 3.2, Page 15",
        )
        ```
    """

    document_id: UUID
    text: str
    category: RequirementCategory
    priority: RequirementPriority
    extracted_from: str

    def __post_init__(self) -> None:
        """Validate requirement on creation."""
        if not self.text or not self.text.strip():
            from asdefcon_shared.domain import ValidationError

            raise ValidationError("Requirement text cannot be empty")

        if len(self.text) > 10000:
            from asdefcon_shared.domain import ValidationError

            raise ValidationError(
                "Requirement text too long",
                {"max_length": 10000, "actual_length": len(self.text)},
            )

    def update_priority(self, new_priority: RequirementPriority) -> None:
        """
        Update the priority of this requirement.

        Args:
            new_priority: New priority level

        Example:
            ```python
            requirement.update_priority(RequirementPriority.HIGH)
            ```
        """
        self.priority = new_priority
        self._touch()

    def update_category(self, new_category: RequirementCategory) -> None:
        """
        Update the category of this requirement.

        Args:
            new_category: New requirement category

        Example:
            ```python
            requirement.update_category(RequirementCategory.TECHNICAL)
            ```
        """
        self.category = new_category
        self._touch()

    def is_critical(self) -> bool:
        """
        Check if this is a critical requirement.

        Returns:
            True if priority is HIGH

        Example:
            ```python
            if requirement.is_critical():
                # Handle critical requirement
                pass
            ```
        """
        return self.priority == RequirementPriority.HIGH
