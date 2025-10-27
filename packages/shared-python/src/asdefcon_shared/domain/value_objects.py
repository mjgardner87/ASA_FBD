"""Common value objects used across services."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import ClassVar
from uuid import UUID

from .base import ValueObject
from .exceptions import ValidationError


@dataclass(frozen=True)
class TenantId(ValueObject):
    """
    Value object representing a tenant identifier.

    Used for multi-tenancy to isolate data between organizations.

    Example:
        ```python
        tenant_id = TenantId(UUID("123e4567-e89b-12d3-a456-426614174000"))
        ```
    """

    value: UUID

    def __post_init__(self) -> None:
        if not isinstance(self.value, UUID):
            raise ValidationError(
                "TenantId must be a UUID",
                {"provided": type(self.value).__name__},
            )

    def __str__(self) -> str:
        return str(self.value)


@dataclass(frozen=True)
class UserId(ValueObject):
    """
    Value object representing a user identifier.

    Example:
        ```python
        user_id = UserId(UUID("123e4567-e89b-12d3-a456-426614174001"))
        ```
    """

    value: UUID

    def __post_init__(self) -> None:
        if not isinstance(self.value, UUID):
            raise ValidationError(
                "UserId must be a UUID",
                {"provided": type(self.value).__name__},
            )

    def __str__(self) -> str:
        return str(self.value)


@dataclass(frozen=True)
class Email(ValueObject):
    """
    Value object representing an email address.

    Performs basic email validation.

    Example:
        ```python
        email = Email("user@defence.gov.au")
        ```
    """

    EMAIL_PATTERN: ClassVar[re.Pattern] = re.compile(
        r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    )

    value: str

    def __post_init__(self) -> None:
        if not self.EMAIL_PATTERN.match(self.value):
            raise ValidationError(
                "Invalid email address format",
                {"email": self.value},
            )
        # Force lowercase for consistency
        object.__setattr__(self, "value", self.value.lower())

    def __str__(self) -> str:
        return self.value

    @property
    def domain(self) -> str:
        """Get the domain part of the email."""
        return self.value.split("@")[1]
