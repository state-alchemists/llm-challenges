import re


def slugify(title: str) -> str:
    """URL slug for a product title: lowercase words joined by hyphens."""
    words = re.findall(r"[a-z0-9]+", title.lower())
    return "-".join(words)
