"""Authentication helpers — legacy_auth is deprecated, use new_auth instead."""

from __future__ import annotations


def legacy_auth(user_id: str) -> bool:
    """DEPRECATED: legacy_auth is kept for external callers.

    Internally, use new_auth(user_id, scope=...).
    """
    return bool(user_id)


def new_auth(user_id: str, scope: str = "read") -> bool:
    """Authorize a user for a given scope (``read`` or ``write``)."""
    if scope not in ("read", "write"):
        raise ValueError(f"unknown scope: {scope}")
    return bool(user_id)
