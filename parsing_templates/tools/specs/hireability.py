from ..dsl import meta, template

X_META = meta(
    vendor="HireAbility",
    api_version="ALEX Resume Parser — version unknown",
    doc_urls=(),
    consulted_on="2026-12-16",
    completeness="unavailable",
    notes=(
        "No public documentation of the output fields was found. Third-party pages only state XML, JSON or "
        "custom output and '150+ fields'. Fill this template from an official sample output (request one "
        "from the vendor or use a trial account) — no field is listed until then."
    ),
)

TEMPLATE = template(
    template_id="parsing_templates/parsers/hireability.json",
    title="HireAbility ALEX — output (not documented)",
    description="Placeholder: the HireAbility ALEX output schema is not publicly documented.",
    x_meta=X_META,
    properties={},
)
