from ..fields.dates import UNRECOGNIZED, date_tokens
from ..models import reading_lines
from .base import finding_if, thresholds

CHECK_ID, SEVERITY = "date_formats", "medium"


def check(document, sections, config):
    months = config["keywords"]["months"]
    formats = sorted({name for line in reading_lines(document) for name, _ in date_tokens(line.text, months)})
    triggered = UNRECOGNIZED in formats or len(formats) > thresholds(config)["max_date_formats"]
    return finding_if(triggered, CHECK_ID, SEVERITY, {"count": len(formats), "formats": formats})
