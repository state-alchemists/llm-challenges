import re
from collections import Counter

_WORD = re.compile(r"\w+(?:'\w+)?")


def word_count(text: str) -> int:
    return len(_WORD.findall(text))


def top_words(text: str, n: int = 3) -> list[tuple[str, int]]:
    words = _WORD.findall(text.lower())
    counts = Counter(words)
    # Sort by count descending, then word ascending
    sorted_words = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return sorted_words[:n]
