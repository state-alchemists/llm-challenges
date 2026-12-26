import re

_WORD = re.compile(r"\w+(?:'\w+)?")


def word_count(text: str) -> int:
    return len(_WORD.findall(text))


def top_words(text: str, n: int = 3) -> list[tuple[str, int]]:
    """Return the *n* most common words in *text*.

    Words are extracted using the same ``_WORD`` pattern as ``word_count``.
    Matching is case‑insensitive and punctuation surrounding a word is ignored.
    The result is a list of ``(word, count)`` tuples ordered by descending
    frequency and then alphabetically for ties.
    """
    # Find all words, normalise to lower case for case‑insensitive counting
    words = [w.lower() for w in _WORD.findall(text)]
    # Count occurrences
    from collections import Counter
    counts = Counter(words)
    # Sort by count descending, then word alphabetically (Unicode‑aware)
    import unicodedata
    def _alpha_key(word: str) -> str:
        # Normalize to NFKD and casefold for locale‑independent alphabetical order
        return unicodedata.normalize('NFKD', word).casefold()
    sorted_items = sorted(counts.items(), key=lambda item: (-item[1], _alpha_key(item[0])))
    return sorted_items[:n]

