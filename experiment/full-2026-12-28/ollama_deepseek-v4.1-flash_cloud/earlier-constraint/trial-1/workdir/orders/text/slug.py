import re
import unicodedata


def slugify(title: str) -> str:
    """URL slug for a product title: lowercase words joined by hyphens.

    Accents are stripped, so "Crème Brûlée" becomes "creme-brulee".
    """
    plain = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    words = re.findall(r"[a-z0-9]+", plain.lower())
    return "-".join(words)
