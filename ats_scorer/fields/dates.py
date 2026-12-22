import re

from .text import normalize, strip_accents

UNRECOGNIZED = "unrecognized"


def month_alternation(months):
    return "|".join(sorted((re.escape(month) for month in months), key=len, reverse=True))


def date_patterns(months):
    month = f"(?:{month_alternation(months)})"
    # order matters: longer formats are matched (and masked) before their sub-parts
    return (
        ("dd/mm/yyyy", re.compile(r"\b\d{1,2}([/.-])\d{1,2}\1\d{4}\b")),
        (UNRECOGNIZED, re.compile(rf"\b{month}\.?\s*'\d{{2}}\b|'\d{{2}}\b")),
        ("month yyyy", re.compile(rf"\b{month}\.?\s+\d{{4}}\b")),
        ("mm/yyyy", re.compile(r"\b\d{1,2}/\d{4}\b")),
        ("mm.yyyy", re.compile(r"\b\d{1,2}\.\d{4}\b")),
        ("yyyy/mm", re.compile(r"\b(?:19|20)\d{2}[/-]\d{1,2}\b(?![/-]?\d)")),
        ("yyyy", re.compile(r"\b(?:19|20)\d{2}\b")),
    )


def date_tokens(text, months):
    remaining = strip_accents(text).lower()
    tokens = []
    for name, pattern in date_patterns(months):
        tokens += [(name, match.group(0)) for match in pattern.finditer(remaining)]
        # blank out what was matched so shorter patterns do not match it again
        remaining = pattern.sub(lambda match: " " * len(match.group(0)), remaining)
    return tokens


def has_date(text, months):
    return any(name != UNRECOGNIZED for name, _ in date_tokens(text, months))


def is_date_line(text, months, present_words):
    tokens = date_tokens(text, months)
    leftover = normalize(text)
    for _, token in tokens:
        leftover = leftover.replace(normalize(token), " ")
    for word in present_words:
        leftover = leftover.replace(normalize(word), " ")
    # a line made only of dates and range punctuation, e.g. "09/2003 – Present"
    return bool(tokens) and not re.sub(r"[\s'&-]", "", leftover)
