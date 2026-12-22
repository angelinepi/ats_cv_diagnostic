from .live.project import fields_in_response, unwrap


def live_fields(responses, field_map):
    parsers = field_map["parsers"]
    unknown = sorted(set(responses) - set(parsers))
    if unknown:
        raise ValueError(f"unknown parser(s) in live responses: {unknown}")
    return {
        parser: fields_in_response(unwrap(response, parsers[parser].get("response_root")), parsers[parser]["fields"])
        for parser, response in responses.items()
    }


def compare_row(field, local_found, live_found, parsers):
    local = field in local_found
    live = {
        parser: (field in found) if field in parsers[parser]["fields"] else None
        for parser, found in live_found.items()
    }
    verdicts = [value for value in live.values() if value is not None]
    return {"field": field, "local": local, "live": live, "agree": all(value == local for value in verdicts)}


def compare(local_found, live_found, field_map):
    parsers = field_map["parsers"]
    return [compare_row(field, local_found, live_found, parsers) for field in field_map["canonical_fields"]]
