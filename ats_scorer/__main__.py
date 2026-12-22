import argparse
import sys

from .ats import detect_ats
from .config_loader import load_config, read_json
from .extract import extract
from .live.project import read_response
from .live.recorded import load_responses, parse_spec
from .pipeline import analyze
from .projection import weights_by_parser
from .report import detection_to_markdown, response_to_markdown, to_json, to_markdown

FORMATTERS = {
    "md": lambda result, config: to_markdown(result, config),
    "json": lambda result, config: to_json(result),
}


def parse_args(argv):
    parser = argparse.ArgumentParser(prog="ats_scorer", description="ATS compatibility diagnosis of a CV")
    commands = parser.add_subparsers(dest="command", required=True)
    scan = commands.add_parser("scan", help="diagnose a CV (PDF or DOCX)")
    scan.add_argument("cv", help="path to the CV")
    scan.add_argument("--ats-url", help="careers page URL of the target company")
    scan.add_argument("--format", choices=sorted(FORMATTERS), default="md")
    scan.add_argument(
        "--live-response",
        action="append",
        default=[],
        metavar="PARSER=PATH",
        help="saved JSON response of a real parser for this CV, e.g. affinda=response.json (repeatable)",
    )
    read = commands.add_parser("read-response", help="show what a real parser read, from its saved JSON response")
    read.add_argument("response", metavar="PARSER=PATH", help="e.g. textkernel=live_responses/cv.textkernel.json")
    read.add_argument("--format", choices=sorted(FORMATTERS), default="md")
    detect = commands.add_parser("detect-ats", help="identify the ATS from a careers page URL, without a CV")
    detect.add_argument("url", help="careers page or application form URL")
    detect.add_argument("--format", choices=sorted(FORMATTERS), default="md")
    return parser.parse_args(argv)


def detect_ats_output(args, config):
    ats = detect_ats(args.url, config["ats_registry"])
    return to_json(ats) if args.format == "json" else detection_to_markdown(ats, config)


def scan_output(args, config):
    result = analyze(extract(args.cv), config, args.ats_url, load_responses(args.live_response))
    return FORMATTERS[args.format](result, config)


def read_response_output(args, config):
    parser, path = parse_spec(args.response)
    weights = weights_by_parser(config).get(parser, {})
    essential = config["weights"]["importance"]["essential"]
    readout = read_response(read_json(path), parser, config["field_map"], weights, essential)
    return to_json(readout) if args.format == "json" else response_to_markdown(readout, path, config)


COMMANDS = {"scan": scan_output, "read-response": read_response_output, "detect-ats": detect_ats_output}


def main(argv=None):
    args = parse_args(argv)
    config = load_config()
    output = COMMANDS[args.command](args, config)
    # the console on Windows may not default to UTF-8
    sys.stdout.reconfigure(encoding="utf-8")
    print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
