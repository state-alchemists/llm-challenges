import re
import unicodedata


def slugify(title: str) -> str:
    """URL slug for a product title: lowercase words joined by hyphens."""
    decomposed = unicodedata.normalize("NFKD", title)
    folded = "".join(c for c in decomposed if not unicodedata.combining(c))
    words = re.findall(r"[a-z0-9]+", folded.lower())
    return "-".join(words)
