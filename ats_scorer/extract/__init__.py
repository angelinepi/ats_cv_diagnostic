from pathlib import Path

from ..models import Document
from .docx import read_docx
from .pdf import read_pdf

READERS = {".pdf": read_pdf, ".docx": read_docx}


def unsupported(path):
    path = Path(path)
    return Document(
        file_name=path.name,
        file_type=path.suffix.lstrip(".").lower() or "unknown",
        file_size=path.stat().st_size,
        page_count=0,
        page_width=0.0,
        lines=(),
    )


def extract(path):
    return READERS.get(Path(path).suffix.lower(), unsupported)(path)
