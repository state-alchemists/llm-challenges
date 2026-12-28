import re

_WORD = re.compile(r"\w+(?:'\w+)?")


def word_count(text: str) -> int:
    return len(_WORD.findall(text))


def top_words(text: str, n: int = 3) -> list[tuple[str, int]]:
    """Return the *n* most common words in *text*.

    Words are matched case‑insensitively using the same ``_WORD`` pattern as
    :func:`word_count`.  Punctuation surrounding a word is ignored because the
    regular expression already skips it.  The result is a list of ``(word,
    count)`` tuples sorted by descending frequency; ties are broken
    alphabetically (Unicode sort order).
    """
    # Find all words, normalise to lower‑case for case‑insensitive counting.
    words = [w.lower() for w in _WORD.findall(text)]
    # Use Counter to count occurrences.
    from collections import Counter

    counts = Counter(words)
    # Sort by count descending, then word alphabetically.
    sorted_items = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return sorted_items[:n]

