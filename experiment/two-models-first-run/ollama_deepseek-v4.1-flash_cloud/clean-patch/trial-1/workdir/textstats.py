import re
import unicodedata
from collections import Counter

_WORD = re.compile(r"\w+(?:'\w+)?")


def word_count(text: str) -> int:
    return len(_WORD.findall(text))


def _display_form(token: str) -> str:
    """Lowercase a token, composed, so equal words share one spelling."""
    return unicodedata.normalize("NFC", token.lower())


def _sort_key(word: str) -> tuple[str, str]:
    """Alphabetical key: case- and accent-insensitive, so "ça" sorts as "ca"."""
    stripped = "".join(
        ch
        for ch in unicodedata.normalize("NFKD", word)
        if not unicodedata.combining(ch)
    )
    return stripped.casefold(), word


def top_words(text: str, n: int = 3) -> list[tuple[str, int]]:
    """Return the ``n`` most common words in ``text`` as ``(word, count)``.

    Words are matched case-insensitively and punctuation around them is
    ignored, for any script. Ties are broken alphabetically, ignoring case
    and accents. The returned words are lowercased.
    """
    if n <= 0:
        return []
    # NFC first, so a decomposed "e" + accent stays one word instead of two.
    tokens = _WORD.findall(unicodedata.normalize("NFC", text))
    counts = Counter(_display_form(token) for token in tokens)
    ranked = sorted(counts.items(), key=lambda item: (-item[1], _sort_key(item[0])))
    return ranked[:n]
