from .base import finding_if

CHECK_ID, SEVERITY = "tables_and_text_boxes", "medium"


def check(document, sections, config):
    params = {"tables": document.table_count, "text_boxes": document.text_box_count}
    return finding_if(any(params.values()), CHECK_ID, SEVERITY, params)
