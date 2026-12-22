from .base import finding_if, thresholds

CHECK_ID, SEVERITY = "file_properties", "low"
ACCEPTED_TYPES = ("pdf", "docx")
BYTES_PER_MB = 1024 * 1024


def check(document, sections, config):
    limits = thresholds(config)
    size_mb = round(document.file_size / BYTES_PER_MB, 2)
    triggered = (
        document.file_type not in ACCEPTED_TYPES
        or document.page_count > limits["max_pages"]
        or size_mb > limits["max_file_mb"]
    )
    params = {"pages": document.page_count or "?", "size_mb": size_mb, "file_type": document.file_type}
    return finding_if(triggered, CHECK_ID, SEVERITY, params)
