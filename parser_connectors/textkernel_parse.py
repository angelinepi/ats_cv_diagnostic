# Sends ONE CV to the Textkernel Tx v10 parser and stores the raw response.
# Follows the Textkernel Acceptable Use Policy: a single call, never a retry, never a re-submission.

import argparse
import base64
import configparser
import hashlib
import json
import socket
import sys
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESPONSES_DIR = ROOT / "live_responses"
REGISTRY = RESPONSES_DIR / "submissions.json"
SECTION = "textkernel"
PLACEHOLDER = "..."
SUPPORTED_SUFFIXES = (".pdf", ".docx", ".doc", ".rtf", ".txt")
REGIONS = ("eu", "us", "au")
TIMEOUT_SECONDS = 120
AUTH_ERRORS = (401, 403)


class Refusal(Exception):
    pass


def parse_credentials(text):
    parser = configparser.ConfigParser(comment_prefixes=("#", ";"))
    try:
        parser.read_string(text)
    except configparser.Error:
        # never echo the file content: it holds secrets
        raise Refusal("fichier d'identifiants illisible : format attendu [textkernel] / account_id = … / service_key = …")
    values = [parser.get(SECTION, key, fallback="").strip() for key in ("account_id", "service_key")]
    if not all(values) or PLACEHOLDER in values:
        raise Refusal("complétez votre fichier d'identifiants : section [textkernel], clés account_id et service_key")
    return tuple(values)


def fingerprint(content):
    return hashlib.sha256(content).hexdigest()


def refusal_reason(suffix, size, digest, registry):
    if suffix.lower() not in SUPPORTED_SUFFIXES:
        return f"type de fichier non pris en charge ({suffix or 'sans extension'}) : {', '.join(SUPPORTED_SUFFIXES)}"
    if size == 0:
        return "fichier vide"
    entry = registry.get(digest)
    if entry is None:
        return None
    if entry["status"] == "ok":
        return f"document déjà analysé le {entry['date']} : réponse dans {entry['response']}"
    return (
        f"document déjà envoyé le {entry['date']} et en échec ({entry['code']}) : "
        "les règles de Textkernel interdisent de le renvoyer"
    )


def build_request(region, account_id, service_key, content, today):
    url = f"https://api.{region}.textkernel.com/tx/v10/parser/resume"
    headers = {"Content-Type": "application/json", "Tx-AccountId": account_id, "Tx-ServiceKey": service_key}
    body = {"DocumentAsBase64String": base64.b64encode(content).decode("ascii"), "DocumentLastModified": today}
    return url, headers, json.dumps(body).encode("utf-8")


def info_of(payload):
    info = payload.get("Info") if isinstance(payload, dict) else None
    return info if isinstance(info, dict) else {}


def judge(http_status, payload):
    value = payload.get("Value") if isinstance(payload, dict) else None
    has_resume = http_status == 200 and isinstance(value, dict) and isinstance(value.get("ResumeData"), dict)
    code = info_of(payload).get("Code") or f"HTTP {http_status}"
    return ("ok" if has_resume else "failed"), code


def registry_entry(name, status, code, response_path, today):
    return {"file": name, "status": status, "code": code, "response": response_path, "date": today}


def read_json_or_empty(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def send_once(url, headers, body):
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        raw = error.read().decode("utf-8", errors="replace")
        try:
            return error.code, json.loads(raw)
        except json.JSONDecodeError:
            return error.code, {}


def parse_args(argv):
    parser = argparse.ArgumentParser(description="Envoie UN CV au parseur Textkernel (Tx v10) et enregistre sa réponse.")
    parser.add_argument("cv", type=Path)
    parser.add_argument("--region", choices=REGIONS, default="eu")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--credentials", type=Path, required=True, help="your own credentials file, kept outside the project")
    return parser.parse_args(argv)


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    args = parse_args(argv)
    today = date.today().isoformat()
    try:
        if not args.cv.is_file():
            raise Refusal(f"fichier introuvable : {args.cv}")
        content = args.cv.read_bytes()
        digest = fingerprint(content)
        registry = read_json_or_empty(REGISTRY)
        reason = refusal_reason(args.cv.suffix, len(content), digest, registry)
        if reason:
            raise Refusal(reason)
        if not args.credentials.is_file():
            raise Refusal(f"fichier d'identifiants introuvable : {args.credentials}")
        account_id, service_key = parse_credentials(args.credentials.read_text(encoding="utf-8"))
    except Refusal as refusal:
        print(f"Refusé : {refusal}")
        return 2

    out = args.out or RESPONSES_DIR / f"{args.cv.stem}.textkernel.json"
    url, headers, body = build_request(args.region, account_id, service_key, content, today)
    print(f"Envoi unique de {args.cv.name} à Textkernel ({args.region})…")
    try:
        http_status, payload = send_once(url, headers, body)
    except urllib.error.URLError as error:
        if isinstance(error.reason, (socket.gaierror, ConnectionRefusedError)):
            # the request never reached Textkernel: nothing was processed, so nothing is recorded
            print("Échec : serveur injoignable (connexion internet ?). Aucun envoi n'a eu lieu.")
            return 1
        http_status, payload = 0, {"Info": {"Code": f"erreur réseau : {error.reason}"}}
    except TimeoutError:
        http_status, payload = 0, {"Info": {"Code": "délai dépassé"}}

    if http_status in AUTH_ERRORS:
        print(f"Échec : identifiants refusés (HTTP {http_status}). Vérifiez votre fichier d'identifiants ; le document n'est pas bloqué.")
        return 1

    status, code = judge(http_status, payload)
    if status == "ok":
        write_json(out, payload)
    registry[digest] = registry_entry(args.cv.name, status, code, str(out) if status == "ok" else None, today)
    write_json(REGISTRY, registry)

    info = info_of(payload)
    credits = (info.get("CustomerDetails") or {}).get("CreditsRemaining")
    print(f"Résultat : {code} — {info.get('Message', '')}".rstrip(" —"))
    if credits is not None:
        print(f"Crédits restants : {credits}")
    if status != "ok":
        print("Document marqué en échec : il ne sera plus jamais renvoyé (règles de Textkernel).")
        return 1
    print(f"Réponse enregistrée : {out}")
    print(f"Comparaison : python -m ats_scorer scan \"{args.cv}\" --live-response textkernel=\"{out}\"")
    return 0


if __name__ == "__main__":
    sys.exit(main())
