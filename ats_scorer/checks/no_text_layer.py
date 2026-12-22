from .base import finding_if, thresholds

CHECK_ID, SEVERITY = "no_text_layer", "critical"
READABLE_TYPES = ("pdf", "docx")


def check(document, sections, config):
    chars = sum(len(line.text) for line in document.lines)
    triggered = document.file_type in READABLE_TYPES and chars < thresholds(config)["min_text_chars"]
    return finding_if(triggered, CHECK_ID, SEVERITY, {"chars": chars, "images": document.image_count})
