import re
import unicodedata


def slugify(title: str) -> str:
    """URL slug for a product title: lowercase words joined by hyphens."""
    words = re.findall(r"[a-z0-9]+", _strip_accents(title.lower()))
    return "-".join(words)


def _strip_accents(text: str) -> str:
    """Turn accented letters into their plain letters, dropping the rest.

    NFKD splits "è" into "e" plus a combining accent, which is then dropped
    by the ASCII encode.
    """
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()

