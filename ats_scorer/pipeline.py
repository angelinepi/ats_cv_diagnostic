from dataclasses import asdict

from .ats import detect_ats
from .checks import run_checks
from .compare import compare, live_fields
from .fields.extractors import extract_fields
from .fields.sections import split_sections, unrecognized_sections
from .models import reading_lines
from .projection import (
    completeness_by_parser,
    coverage_matrix,
    missing_essential,
    shared_weaknesses,
    weights_by_parser,
)
from .scoring import global_score, readability, target_completeness


def analyze(document, config, ats_url=None, live_responses=None):
    weights = config["weights"]
    canonical = config["field_map"]["canonical_fields"]
    lines = reading_lines(document)
    sections = split_sections(lines, config["section_titles"], weights["thresholds"]["max_heading_words"])
    findings = run_checks(document, sections, config)
    found = extract_fields(sections, lines, config["keywords"])
    parser_weights = weights_by_parser(config)
    per_parser = completeness_by_parser(found, parser_weights)
    ats = detect_ats(ats_url, config["ats_registry"]) if ats_url else None
    engine = ats and ats["engine"]
    return {
        "file": document.file_name,
        "score": global_score(
            readability(findings, weights["severity_penalty"]),
            target_completeness(per_parser, engine),
            findings,
            weights,
        ),
        "ats": ats,
        "findings": [asdict(finding) for finding in findings],
        "unrecognized_sections": unrecognized_sections(sections, weights["thresholds"]["preview_chars"]),
        "fields_found": [field for field in canonical if field in found],
        "missing_essential": missing_essential(found, parser_weights, canonical, weights["importance"]["essential"]),
        "completeness_by_parser": per_parser,
        "matrix": coverage_matrix(found, parser_weights, canonical),
        "shared_weaknesses": shared_weaknesses(found, parser_weights, canonical),
        "live": compare(found, live_fields(live_responses, config["field_map"]), config["field_map"])
        if live_responses
        else None,
    }
