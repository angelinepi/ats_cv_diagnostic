from parsing_templates.tools.dsl import leaves


def leaf_importances(template):
    return {path: node.get("x-importance") for path, node in leaves(template)} if template["properties"] else {}


def unknown_paths(template, field_paths):
    importances = leaf_importances(template)
    return [path for paths in field_paths.values() for path in paths if path not in importances]


def field_weights(template, field_paths, importance_weights):
    importances = leaf_importances(template)
    return {
        field: max(importance_weights[importances[path]] for path in paths)
        for field, paths in field_paths.items()
        if paths
    }


def weights_by_parser(config):
    importance_weights = config["weights"]["importance"]
    return {
        parser: field_weights(config["templates"][parser], spec["fields"], importance_weights)
        for parser, spec in config["field_map"]["parsers"].items()
    }


def completeness(found, weights):
    if not weights:
        return None
    return round(100 * sum(weight for field, weight in weights.items() if field in found) / sum(weights.values()), 1)


def completeness_by_parser(found, parser_weights):
    return {parser: completeness(found, weights) for parser, weights in parser_weights.items()}


def documented(parser_weights):
    return {parser: weights for parser, weights in parser_weights.items() if weights}


def coverage_matrix(found, parser_weights, canonical_fields):
    return [
        {
            "field": field,
            "cv": field in found,
            "parsers": {
                parser: (field in found) if field in weights else None
                for parser, weights in documented(parser_weights).items()
            },
        }
        for field in canonical_fields
    ]


def max_weight(field, parser_weights):
    return max((weights.get(field, 0) for weights in parser_weights.values()), default=0)


def shared_weaknesses(found, parser_weights, canonical_fields):
    parsers = documented(parser_weights).values()
    missing = [field for field in canonical_fields if field not in found and all(field in w for w in parsers)]
    return sorted(missing, key=lambda field: -max_weight(field, parser_weights))


def missing_essential(found, parser_weights, canonical_fields, essential_weight):
    return [
        field
        for field in canonical_fields
        if field not in found and max_weight(field, parser_weights) == essential_weight
    ]
