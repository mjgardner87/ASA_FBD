"""
Deliverable entity within the Document aggregate.

A Deliverable represents a tangible output or product identified in source documents.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from uuid import UUID

from asdefcon_shared.domain import Entity, ValidationError

from .value_objects import DeliverableType


@dataclass
class Deliverable(Entity):
    """
    Entity representing a deliverable extracted from a document.

    Deliverables are part of the Document aggregate and represent tangible
    outputs like hardware, software, documents, services, or training that
    must be provided as part of the contract.

    Attributes:
        id: Unique identifier
        document_id: ID of the parent document
        name: Name of the deliverable
        description: Detailed description
        due_date: When the deliverable is due (optional)
        type: Type of deliverable (hardware, software, etc.)
        created_at: When the deliverable was created
        updated_at: When the deliverable was last updated

    Example:
        ```python
        from datetime import date

        deliverable = Deliverable(
            document_id=doc_id,
            name="Training Manual",
            description="Comprehensive operator training documentation",
            due_date=date(2025, 12, 31),
            type=DeliverableType.DOCUMENT,
        )
        ```
    """

    document_id: UUID
    name: str
    description: str
    due_date: date | None
    type: DeliverableType

    def __post_init__(self) -> None:
        """Validate deliverable on creation."""
        if not self.name or not self.name.strip():
            raise ValidationError("Deliverable name cannot be empty")

        if len(self.name) > 500:
            raise ValidationError(
                "Deliverable name too long",
                {"max_length": 500, "actual_length": len(self.name)},
            )

    def update_due_date(self, new_date: date | None) -> None:
        """
        Update the due date for this deliverable.

        Args:
            new_date: New due date (None to clear)

        Example:
            ```python
            from datetime import date

            deliverable.update_due_date(date(2026, 6, 30))
            ```
        """
        self.due_date = new_date
        self._touch()

    def is_overdue(self, current_date: date | None = None) -> bool:
        """
        Check if this deliverable is overdue.

        Args:
            current_date: Date to check against (defaults to today)

        Returns:
            True if deliverable has a due date and it has passed

        Example:
            ```python
            from datetime import date

            if deliverable.is_overdue():
                # Send reminder or escalate
                pass
            ```
        """
        if self.due_date is None:
            return False

        check_date = current_date or date.today()
        return check_date > self.due_date

    def is_documentation(self) -> bool:
        """
        Check if this is a documentation deliverable.

        Returns:
            True if type is DOCUMENT
        """
        return self.type == DeliverableType.DOCUMENT
