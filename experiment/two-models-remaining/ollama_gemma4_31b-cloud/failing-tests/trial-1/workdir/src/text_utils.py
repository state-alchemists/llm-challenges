"""Text normalization helpers."""

from __future__ import annotations


import re

def slugify(text: str) -> str:
    """Convert text to a URL-safe slug.

    Examples
    --------
    >>> slugify("Hello, World!")
    'hello-world'
    >>> slugify("  multiple   spaces  ")
    'multiple-spaces'
    """
    # Replace non-alphanumeric characters (that are not spaces/hyphens) with nothing
    # Keep spaces and hyphens to be collapsed later
    normalized = "".join(c.lower() if c.isalnum() or c.isspace() or c == "-" else "" for c in text)
    # Replace spaces and hyphens with a single hyphen
    slug = re.sub(r"[\s-]+", "-", normalized)
    return slug.strip("-")


def truncate(text: str, max_len: int, suffix: str = "…") -> str:
    """Truncate text to at most max_len characters including the suffix.

    If text is already short enough, return it unchanged.
    """
    if len(text) <= max_len:
        return text
    return text[:max_len - len(suffix)] + suffix
