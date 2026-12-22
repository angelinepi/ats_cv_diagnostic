from pathlib import Path

import docx
from docx.oxml.ns import qn
from docx.table import Table

from ..models import Document, Line

HEADING_STYLE_PREFIXES = ("heading", "titre", "title")


def paragraph_line(paragraph, region):
    runs = [run for run in paragraph.runs if run.text.strip()]
    sizes = [run.font.size.pt for run in runs if run.font.size is not None]
    style_name = (paragraph.style.name or "").lower() if paragraph.style is not None else ""
    return Line(
        text=paragraph.text.strip(),
        font_size=max(sizes, default=0.0),
        bold=bool(runs) and all(run.bold for run in runs),
        styled_heading=style_name.startswith(HEADING_STYLE_PREFIXES),
        region=region,
    )


def table_lines(table):
    # a merged cell is returned once per grid cell it spans: key by the underlying XML cell
    cells = {cell._tc: cell for row in table.rows for cell in row.cells}.values()
    return [paragraph_line(paragraph, "table") for cell in cells for paragraph in cell.paragraphs]


def body_lines(document):
    return [
        line
        for block in document.iter_inner_content()
        for line in (table_lines(block) if isinstance(block, Table) else [paragraph_line(block, "body")])
    ]


def part_lines(parts, region):
    return [paragraph_line(paragraph, region) for part in parts for paragraph in part.paragraphs]


def text_box_texts(document):
    # text boxes live in w:txbxContent and are invisible to document.paragraphs
    boxes = document.element.body.xpath(".//w:txbxContent")
    return [" ".join(t.text or "" for t in box.xpath(".//w:t")).strip() for box in boxes]


def column_count(document):
    counts = [
        int(cols.get(qn("w:num")) or 1)
        for section in document.sections
        for cols in section._sectPr.xpath("./w:cols")
    ]
    return max(counts, default=1)


def read_docx(path):
    path = Path(path)
    document = docx.Document(path)
    headers = [section.header for section in document.sections if not section.header.is_linked_to_previous]
    footers = [section.footer for section in document.sections if not section.footer.is_linked_to_previous]
    boxes = text_box_texts(document)
    lines = (
        part_lines(headers, "header")
        + body_lines(document)
        + [Line(text=text, region="text_box") for text in boxes]
        + part_lines(footers, "footer")
    )
    return Document(
        file_name=path.name,
        file_type="docx",
        file_size=path.stat().st_size,
        page_count=0,
        page_width=0.0,
        lines=tuple(line for line in lines if line.text),
        image_count=len(document.inline_shapes),
        table_count=len(document.tables),
        text_box_count=len(boxes),
        column_count=column_count(document),
    )
