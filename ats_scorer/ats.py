from urllib.parse import urlparse


def hostname(url):
    # accept bare domains such as "acme.wd3.myworkdayjobs.com/careers"
    return (urlparse(url if "://" in url else f"https://{url}").hostname or "").lower()


def matches(host, domain):
    return host == domain or host.endswith(f".{domain}")


def detect_ats(url, registry):
    host = hostname(url)
    entry = next(
        (entry for entry in registry["entries"] if any(matches(host, domain) for domain in entry["domains"])),
        None,
    )
    return {"url": url, "ats": entry and entry["ats"], "engine": entry and entry["engine"]}
