import json
import sys
from collections import Counter

from jsonschema import Draft202012Validator

from .build import TEMPLATES, TEMPLATES_ROOT, render
from .dsl import CATEGORIES, IMPORTANCE, leaves

META_KEYS = {"vendor", "api_version", "doc_urls", "consulted_on", "completeness", "known_ats"}
COMPLETENESS = {"complete", "partial", "unavailable"}


def leaf_errors(path, node):
    category_ok = node.get("x-category") in CATEGORIES
    importance_ok = node.get("x-importance") in IMPORTANCE.values()
    return [] if category_ok and importance_ok else [f"{path}: bad or missing x-category / x-importance"]


def meta_errors(document):
    x_meta = document.get("x-meta", {})
    missing = sorted(META_KEYS - x_meta.keys())
    errors = [f"x-meta missing {missing}"] if missing else []
    return errors + ([] if x_meta.get("completeness") in COMPLETENESS else ["x-meta.completeness invalid"])


def schema_errors(document):
    try:
        Draft202012Validator.check_schema(document)
        return []
    except Exception as error:
        return [f"invalid JSON Schema: {error}"]


def document_errors(document):
    root_leaves = leaves(document)
    # a template with no field at all (vendor undocumented) is the root object itself, not a leaf
    field_leaves = [] if document["properties"] == {} else root_leaves
    return (
        schema_errors(document)
        + meta_errors(document)
        + [error for path, node in field_leaves for error in leaf_errors(path, node)]
    )


def importance_counts(document):
    if document["properties"] == {}:
        return Counter()
    return Counter(node.get("x-importance") for _, node in leaves(document))


def file_report(relative_path, on_disk, expected):
    document = json.loads(on_disk)
    sync_errors = [] if on_disk == render(expected) else ["out of sync with tools/specs — run tools.build"]
    return relative_path, document_errors(document) + sync_errors, importance_counts(document)


def format_report(relative_path, errors, counts):
    summary = ", ".join(f"{counts[level]} {level}" for level in IMPORTANCE.values())
    status = "OK" if not errors else "FAIL"
    lines = [f"{status:4} {relative_path}: {sum(counts.values())} fields ({summary})"]
    return lines + [f"     - {error}" for error in errors]


def main():
    reports = [
        file_report(path, (TEMPLATES_ROOT / path).read_text(encoding="utf-8"), template)
        for path, template in TEMPLATES.items()
    ]
    for report in reports:
        print("\n".join(format_report(*report)))
    return 1 if any(errors for _, errors, _ in reports) else 0


if __name__ == "__main__":
    sys.exit(main())
