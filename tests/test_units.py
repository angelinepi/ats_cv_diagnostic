import pytest

from ats_scorer.ats import detect_ats
from ats_scorer.compare import compare, live_fields
from ats_scorer.fields.dates import UNRECOGNIZED, date_tokens, is_date_line
from ats_scorer.fields.sections import match_section, title_index
from ats_scorer.live.project import path_tokens, read_response, values_at
from ats_scorer.live.recorded import parse_spec
from ats_scorer.projection import unknown_paths, weights_by_parser
from ats_scorer.report import detection_to_markdown, response_to_markdown, shorten


def test_field_map_points_to_existing_template_leaves(config):
    for parser, spec in config["field_map"]["parsers"].items():
        assert unknown_paths(config["templates"][parser], spec["fields"]) == [], parser


def test_field_map_uses_only_canonical_fields(config):
    canonical = set(config["field_map"]["canonical_fields"])
    for spec in config["field_map"]["parsers"].values():
        assert set(spec["fields"]) <= canonical


@pytest.mark.parametrize(
    "url, ats",
    [
        ("https://acme.wd3.myworkdayjobs.com/en-US/careers", "Workday"),
        ("boards.greenhouse.io/acme", "Greenhouse"),
        ("https://jobs.lever.co/acme", "Lever"),
        ("https://careers.example.com", None),
    ],
)
def test_ats_detection(config, url, ats):
    assert detect_ats(url, config["ats_registry"])["ats"] == ats


def formats(text, config):
    return {name for name, _ in date_tokens(text, config["keywords"]["months"])}


@pytest.mark.parametrize(
    "text, expected",
    [
        ("09/2003 – Aujourd'hui", {"mm/yyyy"}),
        ("sept. 2019 – juin 2022", {"month yyyy"}),
        ("Février 2020 – Août 2021", {"month yyyy"}),
        ("2014-06", {"yyyy/mm"}),
        ("01.09.1991", {"dd/mm/yyyy"}),
        ("sept. '03 – maintenant", {UNRECOGNIZED}),
        ("1996 – 1997", {"yyyy"}),
    ],
)
def test_date_formats(config, text, expected):
    assert formats(text, config) == expected


@pytest.mark.parametrize("text", ["09/2003 – Aujourd'hui", "06/1997 – en cours", "2003 – ce jour"])
def test_date_line_detection(config, text):
    keywords = config["keywords"]
    assert is_date_line(text, keywords["months"], keywords["present"])


def test_job_header_is_not_a_date_line(config):
    keywords = config["keywords"]
    assert not is_date_line("Cartographe principale — Institut des Royaumes Nuageux", keywords["months"], keywords["present"])


@pytest.mark.parametrize(
    "text, section",
    [
        ("EXPÉRIENCES", "experience"),
        ("Expérience professionnelle", "experience"),
        ("Experiences professionnelles", "experience"),
        ("Études", "education"),
        ("Formation", "education"),
        ("Compétences & outils", "skills"),
        ("Compétences :", "skills"),
        ("Langues", "languages"),
        ("Centres d'intérêt", "interests"),
        ("Mes voyages", None),
        ("Expérience de traque des mages noirs dans toute l'Europe", None),
    ],
)
def test_section_titles(config, text, section):
    assert match_section(text, title_index(config["section_titles"]), 5) == section


def test_values_at_walks_lists():
    data = {"a": [{"b": "x"}, {"b": ""}, {"c": 1}]}
    assert values_at(data, path_tokens(".a[].b")) == ["x", ""]
    assert values_at(data, path_tokens(".missing.b")) == []


def test_parse_spec():
    assert parse_spec("affinda=out/response.json") == ("affinda", "out/response.json")
    with pytest.raises(ValueError):
        parse_spec("affinda")


def test_live_comparison_flags_disagreements(config):
    # fictional Affinda-shaped response: finds the e-mail but no skills
    response = {"data": {"contact": {"emails": ["alizee.mercator@example.com"]}, "skills": []}}
    live = live_fields({"affinda": response}, config["field_map"])
    rows = {row["field"]: row for row in compare(frozenset({"email", "skills"}), live, config["field_map"])}
    assert rows["email"]["agree"] and rows["email"]["live"]["affinda"] is True
    assert not rows["skills"]["agree"] and rows["skills"]["live"]["affinda"] is False


def test_live_comparison_rejects_unknown_parser(config):
    with pytest.raises(ValueError):
        live_fields({"unknown": {}}, config["field_map"])


def test_live_textkernel_raw_and_unwrapped_responses_agree(config):
    # fictional Textkernel-shaped response: the parsed CV sits under Value.ResumeData
    resume = {"ContactInformation": {"EmailAddresses": ["alizee.mercator@example.com"]}}
    raw = {"Info": {"Code": "Success"}, "Value": {"ResumeData": resume}}
    found = live_fields({"textkernel": raw}, config["field_map"])["textkernel"]
    assert found == live_fields({"textkernel": resume}, config["field_map"])["textkernel"]
    assert "email" in found


# fictional Textkernel-shaped response: second job badly split, no education found
TEXTKERNEL_RESPONSE = {
    "Info": {"Code": "Success"},
    "Value": {
        "ResumeData": {
            "ContactInformation": {"CandidateName": {"FormattedName": "Alizée Mercator"}},
            "EmploymentHistory": {
                "Positions": [
                    {"JobTitle": {"Raw": "Cartographe principale"}, "Employer": {"Name": {"Raw": "Institut des Royaumes Nuageux"}},
                     "IsCurrent": True},
                    {"JobTitle": {"Raw": "stagiaire"}, "Employer": {"Name": {"Raw": "Aérostière"}}},
                ]
            },
            "Education": None,
        }
    },
}


def readout_of(response, config, parser="textkernel"):
    weights = weights_by_parser(config).get(parser, {})
    return read_response(response, parser, config["field_map"], weights, config["weights"]["importance"]["essential"])


def test_read_response_shows_what_the_parser_read(config):
    readout = readout_of(TEXTKERNEL_RESPONSE, config)
    rows = {row["field"]: row for row in readout["fields"]}
    assert rows["employer"]["values"] == ["Institut des Royaumes Nuageux", "Aérostière"]
    assert rows["job_title"]["values"] == ["Cartographe principale", "stagiaire"]
    assert rows["degree"]["values"] == [] and rows["experience_dates"]["values"] == []
    assert readout["filled"] == 3 and readout["supported"] == 16
    assert "degree" in readout["missing_essential"] and "name" not in readout["missing_essential"]


def test_read_response_rejects_unknown_parser(config):
    with pytest.raises(ValueError):
        readout_of(TEXTKERNEL_RESPONSE, config, parser="unknown")


def test_response_markdown(config):
    text = response_to_markdown(readout_of(TEXTKERNEL_RESPONSE, config), "reponse.json", config)
    assert "Aérostière" in text and "non trouvé" in text and "3 / 16" in text


def test_shorten():
    assert shorten("court", 10) == "court"
    assert shorten("un texte\nbien trop long", 10) == "un texte…"


def test_detection_markdown(config):
    found = detection_to_markdown(detect_ats("https://acme.wd3.myworkdayjobs.com/careers", config["ats_registry"]), config)
    missing = detection_to_markdown(detect_ats("https://framaforms.org/candidature", config["ats_registry"]), config)
    assert "Workday" in found and "Aucun ATS connu" in missing
