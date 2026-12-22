import json
from pathlib import Path

from .specs import affinda, daxtra, hireability, json_resume, rchilli, textkernel

TEMPLATES_ROOT = Path(__file__).resolve().parent.parent

TEMPLATES = {
    "parsers/textkernel.json": textkernel.TEMPLATE,
    "parsers/daxtra.json": daxtra.TEMPLATE,
    "parsers/rchilli.json": rchilli.TEMPLATE,
    "parsers/affinda.json": affinda.TEMPLATE,
    "parsers/hireability.json": hireability.TEMPLATE,
    "standards/json_resume.json": json_resume.TEMPLATE,
}


def render(template):
    return json.dumps(template, indent=2, ensure_ascii=False) + "\n"


def write_all(root, templates):
    for relative_path, template in templates.items():
        target = root / relative_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(template), encoding="utf-8")
        print(f"wrote {relative_path}")


if __name__ == "__main__":
    write_all(TEMPLATES_ROOT, TEMPLATES)
