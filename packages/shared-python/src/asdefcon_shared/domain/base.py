"""
Base classes for Domain-Driven Design patterns.

Provides foundational classes for:
- Value Objects: Immutable objects defined by their attributes
- Entities: Objects with identity that persist over time
- Aggregate Roots: Entities that serve as consistency boundaries
"""

from __future__ import annotations

from abc import ABC
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4


@dataclass(frozen=True)
class ValueObject(ABC):
    """
    Base class for Value Objects.

    Value Objects are immutable and defined by their attributes.
    Two value objects are equal if all their attributes are equal.

    Example:
        ```python
        @dataclass(frozen=True)
        class Money(ValueObject):
            amount: Decimal
            currency: str

            def __post_init__(self):
                if self.amount < 0:
                    raise ValueError("Amount cannot be negative")
        ```
    """

    def __post_init__(self) -> None:
        """Override to add validation logic."""
        pass


@dataclass
class Entity(ABC):
    """
    Base class for Entities.

    Entities have identity and can change over time.
    Two entities are equal if they have the same ID.

    Example:
        ```python
        @dataclass
        class User(Entity):
            name: str
            email: str

            def change_email(self, new_email: str) -> None:
                # Business logic for email change
                self.email = new_email
                self._updated_at = datetime.now(timezone.utc)
        ```
    """

    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __eq__(self, other: Any) -> bool:
        """Entities are equal if they have the same ID."""
        if not isinstance(other, self.__class__):
            return False
        return self.id == other.id

    def __hash__(self) -> int:
        """Hash based on ID for use in sets and dicts."""
        return hash(self.id)

    def _touch(self) -> None:
        """Update the updated_at timestamp."""
        self.updated_at = datetime.now(timezone.utc)


@dataclass
class AggregateRoot(Entity):
    """
    Base class for Aggregate Roots.

    Aggregate Roots are entities that serve as the entry point for
    accessing related entities. They enforce consistency boundaries
    and business invariants.

    Example:
        ```python
        @dataclass
        class Order(AggregateRoot):
            items: list[OrderItem] = field(default_factory=list)
            status: OrderStatus = OrderStatus.DRAFT

            def add_item(self, item: OrderItem) -> None:
                if self.status != OrderStatus.DRAFT:
                    raise InvalidStateTransition("Cannot add items to submitted order")
                self.items.append(item)
                self._touch()
        ```
    """

    version: int = field(default=1)
    """Version number for optimistic locking."""

    def _increment_version(self) -> None:
        """Increment version for optimistic locking."""
        self.version += 1
        self._touch()
