"""
Context management for structured logging.

Provides utilities to add and manage contextual information across log entries.
"""

from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Iterator

import structlog


def add_context(**kwargs: Any) -> None:
    """
    Add context that will be included in all subsequent log entries.

    Useful for adding request-scoped context like tenant_id, user_id, correlation_id.

    Args:
        **kwargs: Key-value pairs to add to log context

    Example:
        ```python
        from asdefcon_shared.logging import add_context, get_logger

        # Add tenant context for all logs in this request
        add_context(tenant_id=tenant_id, user_id=user_id, correlation_id=request_id)

        logger = get_logger(__name__)
        logger.info("processing_started")  # Will include tenant_id, user_id, correlation_id
        ```
    """
    structlog.contextvars.bind_contextvars(**kwargs)


def clear_context(*keys: str) -> None:
    """
    Remove specific keys from the logging context.

    Args:
        *keys: Keys to remove from context

    Example:
        ```python
        clear_context("tenant_id", "user_id")
        ```
    """
    structlog.contextvars.unbind_contextvars(*keys)


@contextmanager
def log_context(**kwargs: Any) -> Iterator[None]:
    """
    Context manager to add temporary logging context.

    Context is automatically removed when exiting the context manager.

    Args:
        **kwargs: Temporary context to add

    Yields:
        None

    Example:
        ```python
        from asdefcon_shared.logging import log_context, get_logger

        logger = get_logger(__name__)

        with log_context(operation="analyze_document", document_id=doc_id):
            logger.info("analysis_started")
            result = await analyze(doc)
            logger.info("analysis_completed", duration_ms=duration)
        # Context automatically cleared after block
        ```
    """
    structlog.contextvars.bind_contextvars(**kwargs)
    try:
        yield
    finally:
        structlog.contextvars.unbind_contextvars(*kwargs.keys())
