from ..config_loader import read_json


def parse_spec(spec):
    parser, separator, path = spec.partition("=")
    if not separator or not parser or not path:
        raise ValueError(f"expected PARSER=PATH, got {spec!r}")
    return parser.strip(), path.strip()


def load_responses(specs):
    return {parser: read_json(path) for parser, path in map(parse_spec, specs)}
