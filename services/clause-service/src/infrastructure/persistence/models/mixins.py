"""
Mixins for common model functionality.

These mixins provide reusable functionality across multiple models:
- TimestampMixin: created_at and updated_at fields
- SoftDeleteMixin: deleted_at field for soft deletes
- AuditMixin: created_by and updated_by fields
"""

from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, declared_attr
from sqlalchemy.dialects.postgresql import UUID as PGUUID


class TimestampMixin:
    """
    Mixin for timestamp fields: created_at and updated_at.

    created_at is set on INSERT.
    updated_at is set on INSERT and UPDATE (via trigger or application logic).
    """

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        comment="Timestamp when the record was created (UTC)",
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
        comment="Timestamp when the record was last updated (UTC)",
    )


class SoftDeleteMixin:
    """
    Mixin for soft delete functionality.

    Records are not physically deleted; instead, deleted_at is set.
    Queries should filter WHERE deleted_at IS NULL for active records.
    """

    deleted_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        default=None,
        comment="Timestamp when the record was soft-deleted (UTC). NULL if active.",
    )

    @property
    def is_deleted(self) -> bool:
        """Check if the record is soft-deleted."""
        return self.deleted_at is not None

    def soft_delete(self) -> None:
        """Soft delete the record by setting deleted_at."""
        self.deleted_at = datetime.now(timezone.utc)

    def restore(self) -> None:
        """Restore a soft-deleted record."""
        self.deleted_at = None


class AuditMixin:
    """
    Mixin for audit tracking: created_by and updated_by.

    These fields track which user (stakeholder) created or last updated the record.
    """

    @declared_attr
    def created_by(cls) -> Mapped[Optional[UUID]]:
        """UUID of the stakeholder who created the record."""
        return mapped_column(
            PGUUID(as_uuid=True),
            ForeignKey("stakeholders.id", ondelete="SET NULL"),
            nullable=True,
            comment="Stakeholder who created the record",
        )

    @declared_attr
    def updated_by(cls) -> Mapped[Optional[UUID]]:
        """UUID of the stakeholder who last updated the record."""
        return mapped_column(
            PGUUID(as_uuid=True),
            ForeignKey("stakeholders.id", ondelete="SET NULL"),
            nullable=True,
            comment="Stakeholder who last updated the record",
        )
