"""Check actual font coverage before measuring or rasterizing."""

import unicodedata
from functools import lru_cache
from fontTools.ttLib import TTFont


@lru_cache(maxsize=64)
def coverage(path):
    with TTFont(path, fontNumber=0, lazy=True) as f:
        return frozenset(f.getBestCmap() or {})


def missing(path, text):
    return [
        c
        for c in dict.fromkeys(text)
        if ord(c) not in coverage(path)
        and unicodedata.category(c) != "Cf"
        and c not in "\n\r\t\ufe0e\ufe0f"
    ]


def check(path, text, where):
    chars = missing(path, text)
    if chars:
        raise ValueError(
            f"{where}: {path.name} missing {chars[0]} U+{ord(chars[0]):04X}. Supply a font covering this script via production assets."
        )
