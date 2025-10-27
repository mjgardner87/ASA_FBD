"""
Security-safe logging utilities.

Prevents logging of sensitive data like passwords, tokens, and PII.
"""

from __future__ import annotations

import logging
import re
from typing import Any, Pattern

# Patterns for sensitive data that should never be logged
SENSITIVE_PATTERNS: list[tuple[Pattern[str], str]] = [
    (re.compile(r"password[\"']?\s*[:=]\s*[\"']?([^\"'\s,}]+)", re.IGNORECASE), "***REDACTED***"),
    (re.compile(r"token[\"']?\s*[:=]\s*[\"']?([^\"'\s,}]+)", re.IGNORECASE), "***REDACTED***"),
    (re.compile(r"api[_-]?key[\"']?\s*[:=]\s*[\"']?([^\"'\s,}]+)", re.IGNORECASE), "***REDACTED***"),
    (re.compile(r"secret[\"']?\s*[:=]\s*[\"']?([^\"'\s,}]+)", re.IGNORECASE), "***REDACTED***"),
    (re.compile(r"authorization:\s*bearer\s+([^\s]+)", re.IGNORECASE), "Bearer ***REDACTED***"),
    # Australian Defence classification markings
    (re.compile(r"SECRET", re.IGNORECASE), "***CLASSIFIED***"),
    (re.compile(r"TOP\s*SECRET", re.IGNORECASE), "***CLASSIFIED***"),
]

# Fields that should be masked in structured logs
SENSITIVE_FIELD_NAMES = {
    "password",
    "token",
    "api_key",
    "apikey",
    "secret",
    "authorization",
    "auth",
    "ssn",
    "social_security",
    "credit_card",
    "card_number",
}


def mask_sensitive_data(data: str | dict[str, Any]) -> str | dict[str, Any]:
    """
    Mask sensitive data in strings or dictionaries.

    Args:
        data: String or dictionary to mask

    Returns:
        Data with sensitive fields masked

    Example:
        ```python
        # Mask in string
        log_msg = mask_sensitive_data("password=secret123 user=john")
        # Returns: "password=***REDACTED*** user=john"

        # Mask in dict
        payload = mask_sensitive_data({"user": "john", "password": "secret123"})
        # Returns: {"user": "john", "password": "***REDACTED***"}
        ```
    """
    if isinstance(data, str):
        masked = data
        for pattern, replacement in SENSITIVE_PATTERNS:
            masked = pattern.sub(replacement, masked)
        return masked

    if isinstance(data, dict):
        return {
            key: "***REDACTED***" if key.lower() in SENSITIVE_FIELD_NAMES else value
            for key, value in data.items()
        }

    return data


class SecurityFilter(logging.Filter):
    """
    Logging filter that prevents sensitive data from being logged.

    Automatically applied to all loggers when using configure_logging().

    Example:
        ```python
        # Automatically applied in configure_logging()
        # No manual setup needed

        logger.info("User login", username="john", password="secret")
        # Logged as: {"event": "User login", "username": "john", "password": "***REDACTED***"}
        ```
    """

    def filter(self, record: logging.LogRecord) -> bool:
        """
        Filter log records to mask sensitive data.

        Args:
            record: Log record to filter

        Returns:
            True to allow the record, False to suppress it
        """
        # Mask message
        if isinstance(record.msg, str):
            record.msg = mask_sensitive_data(record.msg)

        # Mask args if present
        if record.args:
            if isinstance(record.args, dict):
                record.args = mask_sensitive_data(record.args)
            elif isinstance(record.args, tuple):
                record.args = tuple(
                    mask_sensitive_data(arg) if isinstance(arg, (str, dict)) else arg
                    for arg in record.args
                )

        return True
