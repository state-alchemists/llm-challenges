import re
import unicodedata


def slugify(title: str) -> str:
    """URL slug for a product title: lowercase words joined by hyphens."""
    text = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    words = re.findall(r"[a-z0-9]+", text.lower())
    return "-".join(words)
