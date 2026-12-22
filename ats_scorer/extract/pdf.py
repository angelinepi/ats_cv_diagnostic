from pathlib import Path

import pymupdf

from ..models import Document, Line

BOLD_FLAG = 16


def contains(box, x0, y0, x1, y1):
    return box[0] <= x0 and box[1] <= y0 and x1 <= box[2] and y1 <= box[3]


def to_line(raw_line, page_number, table_boxes):
    spans = [span for span in raw_line["spans"] if span["text"].strip()]
    x0, y0, x1, y1 = raw_line["bbox"]
    in_table = any(contains(box, x0, y0, x1, y1) for box in table_boxes)
    return Line(
        text="".join(span["text"] for span in spans).strip(),
        page=page_number,
        x0=x0,
        y0=y0,
        x1=x1,
        y1=y1,
        font_size=max(span["size"] for span in spans),
        bold=all(span["flags"] & BOLD_FLAG for span in spans),
        region="table" if in_table else "body",
    )


def page_lines(page, page_number, table_boxes):
    # sort=True orders blocks top-to-bottom then left-to-right, like a layout-based ATS reader
    blocks = page.get_text("dict", sort=True)["blocks"]
    raw_lines = [line for block in blocks if block.get("type") == 0 for line in block["lines"]]
    return [
        to_line(raw, page_number, table_boxes)
        for raw in raw_lines
        if any(span["text"].strip() for span in raw["spans"])
    ]


def table_boxes(page):
    return [tuple(table.bbox) for table in page.find_tables().tables]


def read_pdf(path):
    path = Path(path)
    with pymupdf.open(path) as pdf:
        tables = [table_boxes(page) for page in pdf]
        lines = tuple(
            line for number, page in enumerate(pdf) for line in page_lines(page, number, tables[number])
        )
        return Document(
            file_name=path.name,
            file_type="pdf",
            file_size=path.stat().st_size,
            page_count=pdf.page_count,
            page_width=pdf[0].rect.width if pdf.page_count else 0.0,
            lines=lines,
            image_count=sum(len(page.get_images()) for page in pdf),
            table_count=sum(len(boxes) for boxes in tables),
        )
