import json
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent
CONFIG_DIR = PACKAGE_ROOT / "config"
TEMPLATES_DIR = PACKAGE_ROOT.parent / "parsing_templates"

CONFIG_FILES = {
    "weights": "weights.json",
    "section_titles": "section_titles.json",
    "keywords": "keywords.json",
    "field_map": "field_map.json",
    "ats_registry": "ats_registry.json",
    "messages": "messages_fr.json",
}


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_config(config_dir=CONFIG_DIR, templates_dir=TEMPLATES_DIR):
    config = {key: read_json(Path(config_dir) / name) for key, name in CONFIG_FILES.items()}
    parsers = config["field_map"]["parsers"]
    templates = {parser: read_json(Path(templates_dir) / spec["template"]) for parser, spec in parsers.items()}
    return config | {"templates": templates}
