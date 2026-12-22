from statistics import mean


def readability(findings, penalties):
    return max(0, 100 - sum(penalties[finding.severity] for finding in findings))


def target_completeness(per_parser, engine):
    if engine and per_parser.get(engine) is not None:
        return per_parser[engine]
    values = [value for value in per_parser.values() if value is not None]
    return round(mean(values), 1) if values else 0.0


def global_score(readability_score, completeness_score, findings, weights):
    shares = weights["score"]
    raw = shares["readability"] * readability_score + shares["completeness"] * completeness_score
    capped = any(finding.severity == "critical" for finding in findings)
    return {
        "global": round(min(raw, weights["critical_cap"]) if capped else raw),
        "readability": readability_score,
        "completeness": completeness_score,
        "capped": capped,
    }
