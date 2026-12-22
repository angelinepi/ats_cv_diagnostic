from . import (
    contact_in_header_footer,
    date_formats,
    encoding_and_icons,
    file_properties,
    multi_column,
    no_text_layer,
    tables_and_text_boxes,
    unknown_section_titles,
)

CHECKS = (
    no_text_layer,
    multi_column,
    contact_in_header_footer,
    tables_and_text_boxes,
    unknown_section_titles,
    encoding_and_icons,
    date_formats,
    file_properties,
)

SEVERITY_ORDER = ("critical", "high", "medium", "low")


def run_checks(document, sections, config):
    findings = [finding for module in CHECKS for finding in module.check(document, sections, config)]
    return tuple(sorted(findings, key=lambda finding: SEVERITY_ORDER.index(finding.severity)))
