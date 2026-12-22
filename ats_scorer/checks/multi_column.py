from itertools import groupby

from ..fields.dates import is_date_line
from .base import finding_if, thresholds

CHECK_ID, SEVERITY = "multi_column", "high"


def overlap(first, second):
    top = max(min(line.y0 for line in first), min(line.y0 for line in second))
    bottom = min(max(line.y1 for line in first), max(line.y1 for line in second))
    return bottom > top


def split_at(gutter, lines, min_lines):
    left = [line for line in lines if line.x1 < gutter]
    right = [line for line in lines if line.x0 >= gutter]
    return min(len(left), len(right)) >= min_lines and overlap(left, right)


def page_has_columns(page_lines, width, limits, keywords):
    narrow = [line for line in page_lines if line.x1 - line.x0 < width * limits["column_max_width_ratio"]]
    # right-aligned dates next to a job title are common in one-column CVs: they do not make a column
    candidates = [
        line for line in narrow if not is_date_line(line.text, keywords["months"], keywords["present"])
    ]
    # a column exists if some vertical gutter leaves enough side-by-side lines on both sides
    gutters = sorted({line.x0 for line in candidates})
    return any(split_at(gutter, candidates, limits["column_min_lines"]) for gutter in gutters)


def pdf_column_pages(document, config):
    pages = groupby(document.lines, key=lambda line: line.page)
    return [
        page + 1
        for page, lines in pages
        if page_has_columns(list(lines), document.page_width, thresholds(config), config["keywords"])
    ]


def check(document, sections, config):
    if document.file_type == "pdf":
        pages = pdf_column_pages(document, config)
        return finding_if(bool(pages), CHECK_ID, SEVERITY, {"columns": 2, "pages": pages})
    return finding_if(
        document.column_count > 1, CHECK_ID, SEVERITY, {"columns": document.column_count, "pages": []}
    )
