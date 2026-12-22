from pathlib import Path

import docx
import pymupdf
from docx.shared import Pt
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen.canvas import Canvas

from .candidate import CV, EXOTIC_TITLES, ICONS, MESSY_DATES, MESSY_EDUCATION_DATES, STANDARD_TITLES

OUTPUT_DIR = Path(__file__).resolve().parent / "cvs"
SECTION_ORDER = ("summary", "experience", "education", "skills", "languages", "certifications")
SIDEBAR_SECTIONS = ("skills", "languages", "certifications")
MAIN_SECTIONS = ("summary", "experience", "education")

PDF_STYLES = {
    "name": ("Helvetica-Bold", 18),
    "heading": ("Helvetica-Bold", 13),
    "entry": ("Helvetica-Bold", 10),
    "contact": ("Helvetica", 10),
    "text": ("Helvetica", 10),
    "bullet": ("Helvetica", 10),
}
SPACE_BEFORE = {"heading": 10, "entry": 4}
LINE_HEIGHT = 1.4
PAGE_TOP, MARGIN, FULL_WIDTH = 800, 50, 495


def date_range(start, end):
    return f"{start} – {end}"


def default_dates(entries):
    return [(entry["start"], entry["end"]) for entry in entries]


def header_blocks(cv):
    return [("name", cv["name"]), ("text", cv["headline"])]


def contact_blocks(cv, icons=None, keys=("address", "phone", "email")):
    prefix = (lambda key: f"{icons[key]} ") if icons else (lambda key: "")
    return [("contact", prefix(key) + cv[key]) for key in keys]


def job_blocks(job, dates):
    return [
        ("entry", f"{job['title']} — {job['employer']}"),
        ("text", date_range(*dates)),
        *(("bullet", f"• {bullet}") for bullet in job["bullets"]),
    ]


def education_blocks(education, dates):
    return [("entry", education["degree"]), ("text", education["school"]), ("text", date_range(*dates))]


def section_blocks(cv, titles, job_dates=None, education_dates=None):
    jobs = zip(cv["experience"], job_dates or default_dates(cv["experience"]))
    schools = zip(cv["education"], education_dates or default_dates(cv["education"]))
    return {
        "summary": [("text", cv["summary"])],
        "experience": [block for job, dates in jobs for block in job_blocks(job, dates)],
        "education": [block for school, dates in schools for block in education_blocks(school, dates)],
        "skills": [("text", ", ".join(cv["skills"]))],
        "languages": [("text", ", ".join(cv["languages"]))],
        "certifications": [("text", certification) for certification in cv["certifications"]],
    }


def titled(names, titles, contents):
    return [block for name in names for block in [("heading", titles[name]), *contents[name]]]


def one_column(cv, titles=STANDARD_TITLES, icons=None, **dates):
    contents = section_blocks(cv, titles, **dates)
    return header_blocks(cv) + contact_blocks(cv, icons) + titled(SECTION_ORDER, titles, contents)


def draw_column(canvas, blocks, x, top, width):
    y = top
    for kind, text in blocks:
        font, size = PDF_STYLES[kind]
        y -= SPACE_BEFORE.get(kind, 0)
        for part in simpleSplit(text, font, size, width):
            y -= size * LINE_HEIGHT
            canvas.setFont(font, size)
            canvas.drawString(x, y, part)
    return y


def write_pdf(path, columns):
    canvas = Canvas(str(path), pagesize=A4)
    for blocks, x, top, width in columns:
        draw_column(canvas, blocks, x, top, width)
    canvas.save()
    return path


def single_column_pdf(path, blocks):
    return write_pdf(path, [(blocks, MARGIN, PAGE_TOP, FULL_WIDTH)])


def two_column_pdf(path, cv):
    contents = section_blocks(cv, STANDARD_TITLES)
    sidebar = contact_blocks(cv) + titled(SIDEBAR_SECTIONS, STANDARD_TITLES, contents)
    main = titled(MAIN_SECTIONS, STANDARD_TITLES, contents)
    columns_top = PAGE_TOP - 50
    return write_pdf(
        path,
        [
            (header_blocks(cv), MARGIN, PAGE_TOP, FULL_WIDTH),
            (sidebar, MARGIN, columns_top, 160),
            (main, 240, columns_top, 305),
        ],
    )


def image_only_pdf(path, source):
    with pymupdf.open(source) as original, pymupdf.open() as scanned:
        for page in original:
            image = scanned.new_page(width=page.rect.width, height=page.rect.height)
            image.insert_image(image.rect, pixmap=page.get_pixmap(dpi=120))
        scanned.save(path)
    return path


def add_paragraph(document_part, kind, text):
    if kind == "heading":
        return document_part.add_heading(text, level=1)
    paragraph = document_part.add_paragraph()
    run = paragraph.add_run(text)
    run.bold = kind in ("name", "entry")
    run.font.size = Pt(18 if kind == "name" else 10)
    return paragraph


def add_table(document, rows):
    table = document.add_table(rows=len(rows), cols=len(rows[0]))
    for row, values in zip(table.rows, rows):
        for cell, value in zip(row.cells, values):
            cell.text = value
    return table


def write_docx(path, blocks, header=()):
    document = docx.Document()
    for kind, text in header:
        add_paragraph(document.sections[0].header, kind, text)
    for kind, content in blocks:
        add_table(document, content) if kind == "table" else add_paragraph(document, kind, content)
    document.save(path)
    return path


def experience_table(cv):
    return [[job["title"], job["employer"], date_range(job["start"], job["end"])] for job in cv["experience"]]


def tables_docx(path, cv):
    contents = section_blocks(cv, STANDARD_TITLES) | {"experience": [("table", experience_table(cv))]}
    blocks = header_blocks(cv) + contact_blocks(cv) + titled(SECTION_ORDER, STANDARD_TITLES, contents)
    return write_docx(path, blocks)


def header_contact_docx(path, cv):
    contents = section_blocks(cv, STANDARD_TITLES)
    body = header_blocks(cv) + contact_blocks(cv, keys=("address",)) + titled(SECTION_ORDER, STANDARD_TITLES, contents)
    return write_docx(path, body, header=contact_blocks(cv, keys=("phone", "email")))


def build_all(directory=OUTPUT_DIR, cv=CV):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    clean_pdf = single_column_pdf(directory / "clean.pdf", one_column(cv))
    return {
        "clean.pdf": clean_pdf,
        "two_columns.pdf": two_column_pdf(directory / "two_columns.pdf", cv),
        "exotic_titles.pdf": single_column_pdf(directory / "exotic_titles.pdf", one_column(cv, EXOTIC_TITLES)),
        "messy_dates.pdf": single_column_pdf(
            directory / "messy_dates.pdf",
            one_column(cv, job_dates=MESSY_DATES, education_dates=[MESSY_EDUCATION_DATES]),
        ),
        "image_only.pdf": image_only_pdf(directory / "image_only.pdf", clean_pdf),
        "clean.docx": write_docx(directory / "clean.docx", one_column(cv)),
        "tables.docx": tables_docx(directory / "tables.docx", cv),
        "header_contact.docx": header_contact_docx(directory / "header_contact.docx", cv),
        "icons.docx": write_docx(directory / "icons.docx", one_column(cv, icons=ICONS)),
    }


if __name__ == "__main__":
    for name, path in build_all().items():
        print(f"wrote {path}")
