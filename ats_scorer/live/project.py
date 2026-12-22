EMPTY_VALUES = (None, "", [], {})


def path_tokens(path):
    return [token for token in path.split(".") if token]


def values_at(data, tokens):
    if not tokens:
        return [data]
    key, *rest = tokens
    many = key.endswith("[]")
    name = key[:-2] if many else key
    child = data.get(name) if isinstance(data, dict) else None
    if many:
        return [value for item in (child or []) for value in values_at(item, rest)]
    return values_at(child, rest) if child is not None else []


def unwrap(response, root):
    # a raw API response nests the parsed CV under root; a response already cut down to it is used as is
    found = values_at(response, path_tokens(root)) if root else []
    return found[0] if found and isinstance(found[0], dict) else response


def is_filled(value):
    return value not in EMPTY_VALUES


def fields_in_response(response, field_paths):
    return frozenset(
        field
        for field, paths in field_paths.items()
        if any(is_filled(value) for path in paths for value in values_at(response, path_tokens(path)))
    )


def is_readable_value(value):
    # booleans such as IsCurrent are flags, not something the parser read in the CV
    return isinstance(value, (str, int, float)) and not isinstance(value, bool) and is_filled(value)


def field_values(response, paths):
    values = (value for path in paths for value in values_at(response, path_tokens(path)))
    return list(dict.fromkeys(str(value).strip() for value in values if is_readable_value(value)))


def read_response(response, parser, field_map, weights, essential_weight):
    parsers = field_map["parsers"]
    if parser not in parsers:
        raise ValueError(f"unknown parser: {parser!r}")
    spec = parsers[parser]
    data = unwrap(response, spec.get("response_root"))
    fields = [
        {
            "field": field,
            "supported": field in weights,
            "values": field_values(data, spec["fields"].get(field, [])) if field in weights else [],
        }
        for field in field_map["canonical_fields"]
    ]
    supported = [row for row in fields if row["supported"]]
    return {
        "parser": parser,
        "fields": fields,
        "filled": sum(1 for row in supported if row["values"]),
        "supported": len(supported),
        "missing_essential": [
            row["field"] for row in supported if not row["values"] and weights[row["field"]] == essential_weight
        ],
    }
