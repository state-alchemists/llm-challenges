import re
import unicodedata

_WORD = re.compile(r"\w+(?:'\w+)?")


def word_count(text: str) -> int:
    return len(_WORD.findall(text))


def _alphabetical_key(word: str) -> str:
    """Sort key that treats accented letters like their base letter (ç -> c)."""
    decomposed = unicodedata.normalize("NFD", word)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def top_words(text: str, n: int = 3) -> list[tuple[str, int]]:
    """Return the n most common words as (word, count), most common first.

    Comparison is case-insensitive and surrounding punctuation is ignored.
    Ties are broken alphabetically.
    """
    counts: dict[str, int] = {}
    for token in _WORD.findall(text):
        word = token.lower()
        counts[word] = counts.get(word, 0) + 1
    ranked = sorted(
        counts.items(),
        key=lambda item: (-item[1], _alphabetical_key(item[0]), item[0]),
    )
    if n <= 0:
        return []
    return ranked[:n]
