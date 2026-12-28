import re
from collections import Counter

_WORD = re.compile(r"\w+(?:'\w+)?")


def word_count(text: str) -> int:
    return len(_WORD.findall(text))


def top_words(text: str, n: int = 3) -> list[tuple[str, int]]:
    """Return the ``n`` most common words, most common first.

    Matching is case-insensitive (``str.casefold``) and Unicode-aware, so it
    works for any language. Ties are broken alphabetically.
    """
    if n <= 0:
        return []
    counts = Counter(word.casefold() for word in _WORD.findall(text))
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:n]
