import re
import unicodedata
from collections import Counter

_WORD = re.compile(r"\w+(?:'\w+)?")


def word_count(text: str) -> int:
    return len(_WORD.findall(text))


def _alphabetical_key(word: str) -> tuple[str, str]:
    """Locale-independent alphabetical order: base letters first, then the word."""
    base = "".join(
        char
        for char in unicodedata.normalize("NFD", word)
        if not unicodedata.combining(char)
    )
    return base, word


def top_words(text: str, n: int = 3) -> list[tuple[str, int]]:
    if n <= 0:
        return []
    counts = Counter(match.casefold() for match in _WORD.findall(text))
    ranked = sorted(counts.items(), key=lambda item: (-item[1], *_alphabetical_key(item[0])))
    return ranked[:n]
