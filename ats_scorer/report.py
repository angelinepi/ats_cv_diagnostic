import json


def label(value, labels):
    return labels.get(value, str(value))


def format_value(value, labels):
    if isinstance(value, list):
        return ", ".join(label(item, labels) for item in value) or labels["none"]
    return str(value)


def format_finding(finding, messages):
    labels = messages["fields"] | messages["labels"]
    texts = messages["checks"][finding["check"]]
    params = {key: format_value(value, labels) for key, value in finding["params"].items()}
    severity = messages["severity"][finding["severity"]]
    return [
        f"- **[{severity}]** {texts['message'].format(**params)}",
        f"  - {messages['report']['advice']} : {texts['advice']}",
    ]


def yes_no(value, words):
    return words["unsupported"] if value is None else words["found"] if value else words["missing"]


def table(header, rows):
    return [
        "| " + " | ".join(header) + " |",
        "|" + "---|" * len(header),
        *("| " + " | ".join(row) + " |" for row in rows),
    ]


def ats_lines(ats, words):
    if ats is None:
        return []
    if ats["ats"] is None:
        return [f"- {words['ats_not_found']}", ""]
    detail = words["ats_engine_known"].format(engine=ats["engine"]) if ats["engine"] else words["ats_engine_unknown"]
    return [f"- {words['ats']} : **{ats['ats']}** — {detail}", ""]


def score_lines(score, words, cap):
    lines = [
        f"## {words['global_score']} : {score['global']} / 100",
        "",
        f"- {words['readability']} : {score['readability']} / 100",
        f"- {words['completeness']} : {score['completeness']} / 100",
    ]
    return lines + ([f"- {words['capped'].format(cap=cap)}"] if score["capped"] else []) + [""]


def findings_lines(findings, messages):
    words = messages["report"]
    body = [line for finding in findings for line in format_finding(finding, messages)] or [f"- {words['no_findings']}"]
    return [f"## {words['findings']}", "", *body, ""]


def unrecognized_lines(sections, words):
    if not sections:
        return [f"## {words['unrecognized_sections']}", "", f"- {words['none_unrecognized']}", ""]
    rows = [[section["title"], str(section["lines"]), section["preview"]] for section in sections]
    header = [words["section_title"], words["lines_ignored"], words["starts_with"]]
    return [f"## {words['unrecognized_sections']}", "", words["unrecognized_intro"], "", *table(header, rows), ""]


def field_list_lines(title, fields, field_labels, empty_text):
    items = [f"- {field_labels[field]}" for field in fields] or [f"- {empty_text}"]
    return [f"## {title}", "", *items, ""]


def parser_lines(per_parser, words):
    rows = [[parser, words["not_documented"] if value is None else f"{value} / 100"] for parser, value in per_parser.items()]
    return [f"## {words['per_parser']}", "", *table([words["parser"], words["completeness"]], rows), ""]


def matrix_lines(matrix, field_labels, words):
    parsers = list(matrix[0]["parsers"]) if matrix else []
    rows = [
        [field_labels[row["field"]], yes_no(row["cv"], words), *(yes_no(row["parsers"][p], words) for p in parsers)]
        for row in matrix
    ]
    return [f"## {words['matrix']}", "", *table([words["field"], words["cv"], *parsers], rows), ""]


def live_lines(live, field_labels, words):
    if not live:
        return []
    parsers = list(live[0]["live"])
    rows = [
        [
            field_labels[row["field"]],
            yes_no(row["local"], words),
            *(yes_no(row["live"][p], words) for p in parsers),
            words["agree"] if row["agree"] else f"**{words['disagree']}**",
        ]
        for row in live
    ]
    header = [words["field"], words["local"], *parsers, ""]
    return [f"## {words['live']}", "", *table(header, rows), ""]


def to_markdown(result, config):
    messages = config["messages"]
    words, field_labels = messages["report"], messages["fields"]
    return "\n".join(
        [f"# {words['title']}", "", f"{words['file']} : `{result['file']}`", ""]
        + ats_lines(result["ats"], words)
        + score_lines(result["score"], words, config["weights"]["critical_cap"])
        + [f"> {words['estimate']}", ""]
        + findings_lines(result["findings"], messages)
        + unrecognized_lines(result["unrecognized_sections"], words)
        + field_list_lines(words["missing_essential"], result["missing_essential"], field_labels, words["none_missing"])
        + parser_lines(result["completeness_by_parser"], words)
        + field_list_lines(words["shared_weaknesses"], result["shared_weaknesses"], field_labels, messages["labels"]["none"])
        + matrix_lines(result["matrix"], field_labels, words)
        + live_lines(result["live"], field_labels, words)
    )


def to_json(result):
    return json.dumps(result, ensure_ascii=False, indent=2)


def shorten(text, max_chars):
    flat = " ".join(text.split())
    return flat if len(flat) <= max_chars else flat[: max_chars - 1].rstrip() + "…"


def readout_cell(row, words, max_chars):
    if not row["supported"]:
        return words["not_supported"]
    # a pipe would break the Markdown table
    values = [shorten(value, max_chars).replace("|", "/") for value in row["values"]]
    return " ; ".join(values) or f"**{words['not_found']}**"


def response_to_markdown(readout, path, config):
    words, field_labels = config["messages"]["response"], config["messages"]["fields"]
    max_chars = config["weights"]["thresholds"]["preview_chars"]
    rows = [[field_labels[row["field"]], readout_cell(row, words, max_chars)] for row in readout["fields"]]
    return "\n".join(
        [
            f"# {words['title']}",
            "",
            f"{words['file']} : `{path}`",
            f"{words['parser']} : **{readout['parser']}**",
            "",
            words["intro"],
            "",
            f"## {words['filled'].format(filled=readout['filled'], supported=readout['supported'])}",
            "",
        ]
        + field_list_lines(words["missing_essential"], readout["missing_essential"], field_labels, words["none_missing"])
        + [f"## {words['values']}", ""]
        + table([words["field"], words["read_by"].format(parser=readout["parser"])], rows)
        + [""]
    )


def detection_to_markdown(ats, config):
    words = config["messages"]["detect"]
    if ats["ats"] is None:
        verdict = [words["not_found"]]
    else:
        engine = words["engine_known"].format(engine=ats["engine"]) if ats["engine"] else words["engine_unknown"]
        verdict = [words["found"].format(ats=ats["ats"]), "", engine]
    return "\n".join([f"# {words['title']}", "", f"{words['url']} : `{ats['url']}`", "", *verdict, ""])
