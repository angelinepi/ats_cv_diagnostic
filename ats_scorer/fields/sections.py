from statistics import median

from ..models import Sections
from .text import has_email, has_phone, normalize, words

HEADING_SIZE_RATIO = 1.15
UNKNOWN = "unknown"


def title_index(section_titles):
    return {normalize(title): name for name, titles in section_titles.items() for title in titles}


def is_short(text, max_words):
    return 0 < len(words(text)) <= max_words


def match_section(text, index, max_words):
    if not is_short(text, max_words):
        return None
    normalized = normalize(text)
    if normalized in index:
        return index[normalized]
    # accept decorated titles such as "Skills & Tools" or "Experience (selected)"
    return next((name for title, name in index.items() if normalized.startswith(f"{title} ")), None)


def body_font_size(lines):
    sizes = [line.font_size for line in lines if line.font_size > 0]
    return median(sizes) if sizes else 0.0


def looks_like_heading(line, body_size, max_words):
    text = line.text
    if not is_short(text, max_words) or any(char.isdigit() for char in text) or has_email(text):
        return False
    larger = body_size > 0 and line.font_size >= body_size * HEADING_SIZE_RATIO
    shouting = text.upper() == text and len("".join(words(text))) > 2
    return line.styled_heading or larger or shouting


def preview(section_lines, max_chars):
    text = section_lines[0].text if section_lines else ""
    return text if len(text) <= max_chars else text[:max_chars].rstrip() + "…"


def unrecognized_sections(sections, preview_chars):
    return [
        {"title": title, "lines": len(section_lines), "preview": preview(section_lines, preview_chars)}
        for title, section_lines in sections.unknown
    ]


def split_sections(lines, section_titles, max_heading_words):
    index = title_index(section_titles)
    body_size = body_font_size(lines)
    contact, named, unknown = [], {}, []
    current = None
    for position, line in enumerate(lines):
        known = match_section(line.text, index, max_heading_words)
        # the first line is the candidate's name: it is often large but is not a section title
        unknown_heading = (
            known is None
            and position > 0
            and not has_phone(line.text)
            and looks_like_heading(line, body_size, max_heading_words)
        )
        if known:
            current = known
            named.setdefault(known, [])
        elif unknown_heading:
            current = UNKNOWN
            unknown.append((line.text, []))
        elif current is None:
            contact.append(line)
        elif current == UNKNOWN:
            unknown[-1][1].append(line)
        else:
            named[current].append(line)
    return Sections(
        contact=tuple(contact),
        named={name: tuple(section_lines) for name, section_lines in named.items()},
        unknown=tuple((title, tuple(section_lines)) for title, section_lines in unknown),
    )
