"""
Structured logging configuration using structlog.

Provides:
- JSON-formatted logs for production
- Pretty console logs for development
- Security-safe logging (no PII/secrets)
- Request correlation IDs
- Performance timing
"""

from __future__ import annotations

import logging
import sys
from typing import Any

import structlog
from structlog.types import EventDict, Processor

from .security import SecurityFilter


def add_app_context(logger: Any, method_name: str, event_dict: EventDict) -> EventDict:
    """
    Add application context to all log entries.

    Args:
        logger: The logger instance
        method_name: The logging method name
        event_dict: The event dictionary

    Returns:
        Enhanced event dictionary with app context
    """
    event_dict["app"] = "asdefcon"
    event_dict["environment"] = "production"  # Override via env var
    return event_dict


def configure_logging(
    *,
    service_name: str,
    level: str = "INFO",
    json_logs: bool = True,
) -> None:
    """
    Configure structured logging for a service.

    Args:
        service_name: Name of the service (e.g., "document-service")
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        json_logs: If True, output JSON logs (production). If False, pretty console logs (dev)

    Example:
        ```python
        from asdefcon_shared.logging import configure_logging, get_logger

        # In main.py
        configure_logging(service_name="document-service", level="INFO", json_logs=True)

        # In any module
        logger = get_logger(__name__)
        logger.info("document_uploaded", document_id=doc_id, tenant_id=tenant_id)
        ```
    """
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, level.upper()),
    )

    # Add security filter to prevent logging sensitive data
    for handler in logging.root.handlers:
        handler.addFilter(SecurityFilter())

    processors: list[Processor] = [
        structlog.contextvars.merge_contextvars,
        add_app_context,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.UnicodeDecoder(),
    ]

    if json_logs:
        # Production: JSON output
        processors.extend(
            [
                structlog.processors.format_exc_info,
                structlog.processors.JSONRenderer(),
            ]
        )
    else:
        # Development: Pretty console output
        processors.extend(
            [
                structlog.dev.ConsoleRenderer(colors=True),
            ]
        )

    structlog.configure(
        processors=processors,
        wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )

    # Store service name in context
    structlog.contextvars.bind_contextvars(service=service_name)


def get_logger(name: str) -> structlog.BoundLogger:
    """
    Get a structured logger for a module.

    Args:
        name: Module name (use __name__)

    Returns:
        Configured structured logger

    Example:
        ```python
        logger = get_logger(__name__)

        # Log with structured context
        logger.info(
            "document_analyzed",
            document_id=doc_id,
            tenant_id=tenant_id,
            duration_ms=duration,
            requirement_count=len(requirements),
        )

        # Log errors with exception context
        try:
            result = await analyze_document(doc)
        except Exception as e:
            logger.error(
                "document_analysis_failed",
                document_id=doc_id,
                error=str(e),
                exc_info=True,
            )
            raise
        ```
    """
    return structlog.get_logger(name)
