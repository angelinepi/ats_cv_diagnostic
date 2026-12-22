import pytest

from ats_scorer.extract import extract
from ats_scorer.pipeline import analyze
from ats_scorer.report import to_json, to_markdown

CLEAN_FILES = ("clean.pdf", "clean.docx")
CV_FIELDS = {
    "name", "email", "phone", "location", "summary",
    "job_title", "employer", "experience_dates", "job_description",
    "degree", "school", "education_dates",
    "skills", "languages", "certifications",
}


def checks_of(result):
    return {finding["check"] for finding in result["findings"]}


@pytest.mark.parametrize("name", CLEAN_FILES)
def test_clean_cv_has_no_finding(results, name):
    assert results[name]["findings"] == []


@pytest.mark.parametrize("name", CLEAN_FILES)
def test_clean_cv_fields_are_all_found(results, name):
    assert set(results[name]["fields_found"]) == CV_FIELDS


@pytest.mark.parametrize(
    "name, check",
    [
        ("image_only.pdf", "no_text_layer"),
        ("two_columns.pdf", "multi_column"),
        ("header_contact.docx", "contact_in_header_footer"),
        ("tables.docx", "tables_and_text_boxes"),
        ("exotic_titles.pdf", "unknown_section_titles"),
        ("icons.docx", "encoding_and_icons"),
        ("messy_dates.pdf", "date_formats"),
    ],
)
def test_each_trap_triggers_its_check(results, name, check):
    assert check in checks_of(results[name])


def test_unsupported_file_type_is_flagged(tmp_path, config):
    text_cv = tmp_path / "cv.txt"
    text_cv.write_text("Alizée Mercator", encoding="utf-8")
    assert "file_properties" in checks_of(analyze(extract(text_cv), config))


def global_score(results, name):
    return results[name]["score"]["global"]


def test_scores_follow_layout_quality(results):
    assert global_score(results, "clean.pdf") > global_score(results, "two_columns.pdf")
    assert global_score(results, "two_columns.pdf") > global_score(results, "image_only.pdf")
    assert global_score(results, "clean.pdf") > global_score(results, "exotic_titles.pdf")
    assert global_score(results, "clean.docx") > global_score(results, "header_contact.docx")
    assert global_score(results, "clean.docx") > global_score(results, "tables.docx")


def test_critical_finding_caps_the_score(results, config):
    score = results["image_only.pdf"]["score"]
    assert score["capped"] and score["global"] <= config["weights"]["critical_cap"]


def test_contact_in_header_is_not_read(results):
    missing = results["header_contact.docx"]["missing_essential"]
    assert "email" in missing and "phone" in missing


def test_unrecognized_sections_are_listed_with_their_content(results):
    sections = {section["title"]: section for section in results["exotic_titles.pdf"]["unrecognized_sections"]}
    assert "Mes voyages" in sections
    assert sections["Mes voyages"]["lines"] > 0
    assert sections["Mes voyages"]["preview"].startswith("Cartographe principale")


@pytest.mark.parametrize("name", CLEAN_FILES)
def test_clean_cv_has_no_unrecognized_section(results, name):
    assert results[name]["unrecognized_sections"] == []


def test_undocumented_parser_has_no_completeness(results):
    assert results["clean.pdf"]["completeness_by_parser"]["hireability"] is None


@pytest.mark.parametrize("name", ["clean.pdf", "image_only.pdf", "two_columns.pdf"])
def test_reports_render(results, config, name):
    markdown = to_markdown(results[name], config)
    assert f"{results[name]['score']['global']} / 100" in markdown
    assert to_json(results[name]).startswith("{")
