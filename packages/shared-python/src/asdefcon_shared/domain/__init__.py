"""Shared domain patterns and base classes."""

from .base import AggregateRoot, Entity, ValueObject
from .exceptions import DomainException, InvalidStateTransition, ValidationError
from .value_objects import Email, TenantId, UserId

__all__ = [
    "AggregateRoot",
    "Entity",
    "ValueObject",
    "DomainException",
    "InvalidStateTransition",
    "ValidationError",
    "TenantId",
    "UserId",
    "Email",
]
