import re
import unicodedata


def slugify(title: str) -> str:
    """URL slug for a product title: lowercase words joined by hyphens.
    Handles accented characters by normalizing to their ASCII equivalents.
    """
    # Normalize Unicode (NFKD) and drop diacritics, then encode to ASCII
    normalized = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    words = re.findall(r"[a-z0-9]+", normalized.lower())
    return "-".join(words)
