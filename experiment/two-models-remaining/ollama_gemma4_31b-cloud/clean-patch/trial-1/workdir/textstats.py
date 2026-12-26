import re
import unicodedata
from collections import Counter

_WORD = re.compile(r"\w+(?:'\w+)?")


def word_count(text: str) -> int:
    return len(_WORD.findall(text))


def top_words(text: str, n: int = 3) -> list[tuple[str, int]]:
    words = [word.lower() for word in _WORD.findall(text)]
    counts = Counter(words)
    # Sort by count descending, then by word ascending (using NFD for alphabetical order)
    sorted_words = sorted(
        counts.items(),
        key=lambda item: (-item[1], unicodedata.normalize('NFD', item[0]))
    )
    return sorted_words[:n]
