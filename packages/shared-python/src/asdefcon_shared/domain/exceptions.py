"""Domain-level exceptions."""


class DomainException(Exception):
    """Base exception for domain-level errors."""

    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class ValidationError(DomainException):
    """Raised when domain validation fails."""

    pass


class InvalidStateTransition(DomainException):
    """Raised when attempting an invalid state transition."""

    pass


class EntityNotFound(DomainException):
    """Raised when an entity cannot be found."""

    pass


class DuplicateEntityError(DomainException):
    """Raised when attempting to create a duplicate entity."""

    pass


class InvariantViolation(DomainException):
    """Raised when a business invariant is violated."""

    pass
