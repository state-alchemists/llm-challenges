import re
import unicodedata


def slugify(title: str) -> str:
    """URL slug for a product title: lowercase words joined by hyphens, with accented characters converted to their base letters."""
    # Normalize Unicode characters to NFKD form and drop non‑ASCII marks (e.g., accents)
    normalized = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode("ascii")
    # Find alphanumeric words and join with hyphens
    words = re.findall(r"[a-z0-9]+", normalized.lower())
    return "-".join(words)
