from .base import finding_if

CHECK_ID, SEVERITY = "unknown_section_titles", "medium"
CORE_SECTIONS = ("experience", "education", "skills")


def check(document, sections, config):
    missing = [name for name in CORE_SECTIONS if name not in sections.named]
    titles = [title for title, _ in sections.unknown]
    return finding_if(bool(titles or missing), CHECK_ID, SEVERITY, {"titles": titles, "missing": missing})
