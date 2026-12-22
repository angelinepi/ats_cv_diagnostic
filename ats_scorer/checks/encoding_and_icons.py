import re

from .base import finding_if

CHECK_ID, SEVERITY = "encoding_and_icons", "medium"
MAX_EXAMPLES = 5

# private use area (icon fonts), replacement char, ligatures, pictographs and dingbats
SUSPICIOUS = re.compile("[-�ﬀ-ﬆ☀-➿\U0001f300-\U0001faff]")
# characters a PDF font could not map back to unicode
UNMAPPED_GLYPH = re.compile(r"\(cid:\d+\)")


def suspicious_tokens(text):
    return SUSPICIOUS.findall(text) + UNMAPPED_GLYPH.findall(text)


def check(document, sections, config):
    tokens = [token for line in document.lines for token in suspicious_tokens(line.text)]
    examples = [f"U+{ord(token):04X}" if len(token) == 1 else token for token in dict.fromkeys(tokens)]
    params = {"count": len(tokens), "examples": examples[:MAX_EXAMPLES]}
    return finding_if(bool(tokens), CHECK_ID, SEVERITY, params)
