from ..dsl import array, boolean, meta, number, obj, template, text, texts, undocumented

X_META = meta(
    vendor="Affinda",
    api_version="NextGen Resume Parser — response schemaVersion 1.0 (API v3)",
    doc_urls=(
        "https://resume-parser.affinda.com/docs/response-schema",
        "https://docs.affinda.com/resumes/data-extracted",
    ),
    consulted_on="2026-12-16",
    completeness="partial",
    notes=(
        "Describes response.data of the NextGen parser. No typed schema is published for it: types are "
        "inferred from the documented sample. Fields not found are omitted; empty arrays are always present. "
        "Several fields are listed without a documented shape (marked in their description). "
        "The legacy parser (API v2) used other key names (e.g. name.first, phoneNumberDetails)."
    ),
)


def dated(category, importance, extra=None):
    return obj(
        {
            "date": text(category, importance, "ISO date"),
            "precision": text("metadata", "S", "year, month or day"),
        }
        | (extra or {})
    )


def date_range(category, importance):
    current = {"current": boolean(category, importance, "True for 'present'; then date is absent")}
    return obj(
        {
            "durationMonths": number(category, "S"),
            "start": dated(category, importance),
            "end": dated(category, importance, current),
        }
    )


def location(category, importance):
    return undocumented(category, importance, "Structured location; same shape as person.location (not detailed)")


PERSON = obj(
    {
        "name": obj(
            {
                "given": text("contact", "E"),
                "family": text("contact", "E"),
                "middle": undocumented("contact", "S", "Listed without type"),
                "title": undocumented("contact", "S", "Listed without type"),
                "suffix": undocumented("contact", "S", "Listed without type"),
                "preferred": undocumented("contact", "S", "Listed without type"),
                "postNominals": undocumented("contact", "S", "Listed without type"),
            }
        ),
        "dateOfBirth": undocumented("other", "S", "Listed without type"),
        "nationalities": array(undocumented("other", "S", "Item shape not documented")),
        "location": location("contact", "U"),
    }
)

CONTACT = obj(
    {
        "emails": texts("contact", "E"),
        "phoneNumbers": array(
            obj(
                {
                    "callingCode": number("contact", "S"),
                    "countryCode": text("contact", "S"),
                    "formatted": text("contact", "S"),
                    "nationalNumber": text("contact", "S"),
                    "raw": text("contact", "E", "As written in the CV"),
                }
            )
        ),
        "websites": array(
            obj(
                {
                    "domain": text("contact", "S"),
                    "type": text("contact", "S", "e.g. linkedin"),
                    "url": text("contact", "S"),
                }
            )
        ),
    }
)

WORK_EXPERIENCE = array(
    obj(
        {
            "dateRange": date_range("experience", "E"),
            "description": text("experience", "U"),
            "employmentType": text("experience", "S", "e.g. full_time"),
            "jobTitle": text("experience", "E"),
            "location": location("experience", "S"),
            "occupation": obj(
                {
                    "managementLevel": text("experience", "S"),
                    "normalizedTitle": text("experience", "S"),
                }
            ),
            "organization": text("experience", "E"),
        }
    )
)

EDUCATION = array(
    obj(
        {
            "dateRange": date_range("education", "U"),
            "fieldsOfStudy": texts("education", "U"),
            "grade": obj({"metric": text("education", "S")}, "Other grade keys not documented"),
            "institution": text("education", "U"),
            "level": text("education", "S", "e.g. bachelor"),
            "minors": array(undocumented("education", "S", "Item shape not documented")),
            "qualification": text("education", "E"),
            "location": location("education", "S"),
        }
    )
)

SKILLS = array(
    obj(
        {
            "name": text("skills", "E"),
            "text": text("skills", "S", "As written in the CV"),
            "sources": array(obj({"section": text("metadata", "S")})),
            "taxonomy": obj(
                {
                    "affindaId": text("skills", "S"),
                    "isLanguage": boolean("skills", "S"),
                    "isSoftware": boolean("skills", "S"),
                    "type": text("skills", "S"),
                }
            ),
        }
    )
)

PREFERENCES = ("availability", "workAuthorization", "willingToRelocate", "expectedSalary", "preferredWorkLocations")
SHAPELESS_LISTS = ("projects", "publications", "patents", "referees")

PROPERTIES = (
    {
        "person": PERSON,
        "contact": CONTACT,
        "summary": text("summary", "U"),
        "objective": text("summary", "U"),
        "workExperience": WORK_EXPERIENCE,
        "education": EDUCATION,
        "certifications": array(
            obj(
                {
                    "date": dated("certifications", "S"),
                    "issuer": text("certifications", "S"),
                    "name": text("certifications", "U"),
                }
            )
        ),
        "skills": SKILLS,
        "languages": array(obj({"name": text("languages", "U")})),
        "achievements": texts("other", "S"),
        "associations": texts("other", "S"),
        "interests": texts("other", "S"),
        "employmentMetrics": obj(
            {
                "totalExperienceMonths": number("experience", "S"),
                "averageTenureMonths": number("experience", "S"),
                "longestTenureMonths": number("experience", "S"),
                "currentRoleTenureMonths": number("experience", "S"),
                "gaps": array(undocumented("experience", "S", "Item shape not documented")),
            },
            "Values computed by the parser",
        ),
        "headshot": text("metadata", "S", "Base64, only when a photo is found"),
        "rawText": text("metadata", "S"),
        "redactedText": text("metadata", "S"),
    }
    | {key: array(undocumented("other", "S", "Item shape not documented")) for key in SHAPELESS_LISTS}
    | {key: undocumented("other", "S", "Stated preference; shape not documented") for key in PREFERENCES}
)

TEMPLATE = template(
    template_id="parsing_templates/parsers/affinda.json",
    title="Affinda NextGen Resume Parser — data",
    description="Output of the Affinda NextGen resume parser (response.data).",
    x_meta=X_META,
    properties={"data": obj(PROPERTIES)},
)
