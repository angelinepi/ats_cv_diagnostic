SCHEMA_DIALECT = "https://json-schema.org/draft/2020-12/schema"

IMPORTANCE = {"E": "essential", "U": "useful", "S": "secondary"}

CATEGORIES = (
    "contact",
    "summary",
    "experience",
    "education",
    "skills",
    "languages",
    "certifications",
    "other",
    "metadata",
)

CONTAINER_TYPES = ("object", "array")


def nullable(type_name):
    # parsers return null (or omit the key) when a field is not found in the CV
    return [type_name, "null"]


def with_description(node, description):
    return node | {"description": description} if description else node


def leaf(type_name, category, importance, description=None):
    node = {
        "type": nullable(type_name),
        "x-category": category,
        "x-importance": IMPORTANCE[importance],
    }
    return with_description(node, description)


def text(category, importance, description=None):
    return leaf("string", category, importance, description)


def integer(category, importance, description=None):
    return leaf("integer", category, importance, description)


def number(category, importance, description=None):
    return leaf("number", category, importance, description)


def boolean(category, importance, description=None):
    return leaf("boolean", category, importance, description)


def undocumented(category, importance, description="Listed by the vendor, shape not documented"):
    # no "type": the vendor names the field but does not publish its structure
    return {
        "x-category": category,
        "x-importance": IMPORTANCE[importance],
        "description": description,
    }


def obj(properties, description=None):
    return with_description({"type": nullable("object"), "properties": properties}, description)


def array(items, description=None):
    return with_description({"type": nullable("array"), "items": items}, description)


def texts(category, importance, description=None):
    return array(text(category, importance), description)


def leaves(node, path=""):
    if "properties" in node:
        return [leaf for key, child in node["properties"].items() for leaf in leaves(child, f"{path}.{key}")]
    if "items" in node:
        return leaves(node["items"], f"{path}[]")
    return [(path, node)]


def meta(vendor, api_version, doc_urls, consulted_on, completeness, known_ats=(), notes=None):
    base = {
        "vendor": vendor,
        "api_version": api_version,
        "doc_urls": list(doc_urls),
        "consulted_on": consulted_on,
        "completeness": completeness,
        "known_ats": list(known_ats),
    }
    return base | {"notes": notes} if notes else base


def template(template_id, title, description, x_meta, properties):
    return {
        "$schema": SCHEMA_DIALECT,
        "$id": template_id,
        "title": title,
        "description": description,
        "x-meta": x_meta,
        "type": "object",
        "properties": properties,
    }
