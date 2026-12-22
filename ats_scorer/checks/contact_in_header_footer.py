from ..fields.text import has_email, has_phone, has_url
from .base import finding_if

CHECK_ID, SEVERITY = "contact_in_header_footer", "high"
HIDDEN_REGIONS = ("header", "footer", "text_box")
DETECTORS = (("email", has_email), ("phone", has_phone), ("website", has_url))


def check(document, sections, config):
    hidden = [line for line in document.lines if line.region in HIDDEN_REGIONS]
    items = [field for field, detector in DETECTORS if any(detector(line.text) for line in hidden)]
    regions = sorted({line.region for line in hidden})
    return finding_if(bool(items), CHECK_ID, SEVERITY, {"items": items, "regions": regions})
