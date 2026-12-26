import re

_WORD = re.compile(r"\w+(?:'\w+)?")


def word_count(text: str) -> int:
    return len(_WORD.findall(text))
