from dataclasses import dataclass

READING_REGIONS = ("body", "table")


@dataclass(frozen=True)
class Line:
    text: str
    page: int = 0
    x0: float = 0.0
    y0: float = 0.0
    x1: float = 0.0
    y1: float = 0.0
    font_size: float = 0.0
    bold: bool = False
    styled_heading: bool = False
    region: str = "body"


@dataclass(frozen=True)
class Document:
    file_name: str
    file_type: str
    file_size: int
    page_count: int
    page_width: float
    lines: tuple
    image_count: int = 0
    table_count: int = 0
    text_box_count: int = 0
    column_count: int = 1


@dataclass(frozen=True)
class Sections:
    contact: tuple
    named: dict
    unknown: tuple


@dataclass(frozen=True)
class Finding:
    check: str
    severity: str
    params: dict


def reading_lines(document):
    # header/footer and text boxes are left out: many ATS never read them
    return tuple(line for line in document.lines if line.region in READING_REGIONS and line.text.strip())
