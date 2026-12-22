from ..dsl import array, meta, obj, template, text, texts

X_META = meta(
    vendor="JSON Resume (open community standard)",
    api_version="resume-schema, master branch",
    doc_urls=(
        "https://jsonresume.org/schema",
        "https://raw.githubusercontent.com/jsonresume/resume-schema/master/schema.json",
    ),
    consulted_on="2026-12-16",
    completeness="complete",
    notes="Exchange format, not a parser. Dates are ISO 8601 strings where month and day are optional.",
)


def iso_date(category, importance):
    return text(category, importance, "ISO 8601, e.g. 2014-06-29, 2014-06 or 2014")


def dated_entry(category, importance, fields):
    return obj(
        fields
        | {
            "startDate": iso_date(category, importance),
            "endDate": iso_date(category, importance),
        }
    )


def keyword_entry(category, importance, name_key, extra=None):
    return obj({name_key: text(category, importance)} | (extra or {}) | {"keywords": texts(category, "S")})


BASICS = obj(
    {
        "name": text("contact", "E"),
        "label": text("experience", "U", "Current title, e.g. Web Developer"),
        "image": text("contact", "S"),
        "email": text("contact", "E"),
        "phone": text("contact", "E"),
        "url": text("contact", "S"),
        "summary": text("summary", "U"),
        "location": obj(
            {
                key: text("contact", "U")
                for key in ("address", "postalCode", "city", "countryCode", "region")
            }
        ),
        "profiles": array(
            obj({"network": text("contact", "S"), "username": text("contact", "S"), "url": text("contact", "S")})
        ),
    }
)

PROPERTIES = {
    "basics": BASICS,
    "work": array(
        dated_entry(
            "experience",
            "E",
            {
                "name": text("experience", "E", "Employer"),
                "location": text("experience", "S"),
                "description": text("experience", "S", "Description of the employer"),
                "position": text("experience", "E"),
                "url": text("experience", "S"),
                "summary": text("experience", "U"),
                "highlights": texts("experience", "S"),
            },
        )
    ),
    "volunteer": array(
        dated_entry(
            "experience",
            "S",
            {
                "organization": text("experience", "S"),
                "position": text("experience", "S"),
                "url": text("experience", "S"),
                "summary": text("experience", "S"),
                "highlights": texts("experience", "S"),
            },
        )
    ),
    "education": array(
        dated_entry(
            "education",
            "U",
            {
                "institution": text("education", "U"),
                "url": text("education", "S"),
                "area": text("education", "U", "Field of study"),
                "studyType": text("education", "E", "Degree, e.g. Bachelor"),
                "score": text("education", "S"),
                "courses": texts("education", "S"),
            },
        )
    ),
    "awards": array(
        obj(
            {
                "title": text("other", "S"),
                "date": iso_date("other", "S"),
                "awarder": text("other", "S"),
                "summary": text("other", "S"),
            }
        )
    ),
    "certificates": array(
        obj(
            {
                "name": text("certifications", "U"),
                "date": iso_date("certifications", "S"),
                "url": text("certifications", "S"),
                "issuer": text("certifications", "S"),
            }
        )
    ),
    "publications": array(
        obj(
            {
                "name": text("other", "S"),
                "publisher": text("other", "S"),
                "releaseDate": iso_date("other", "S"),
                "url": text("other", "S"),
                "summary": text("other", "S"),
            }
        )
    ),
    "skills": array(keyword_entry("skills", "E", "name", {"level": text("skills", "S")})),
    "languages": array(obj({"language": text("languages", "U"), "fluency": text("languages", "S")})),
    "interests": array(keyword_entry("other", "S", "name")),
    "references": array(obj({"name": text("other", "S"), "reference": text("other", "S")})),
    "projects": array(
        dated_entry(
            "other",
            "S",
            {
                "name": text("other", "S"),
                "description": text("other", "S"),
                "highlights": texts("other", "S"),
                "keywords": texts("other", "S"),
                "url": text("other", "S"),
                "roles": texts("other", "S"),
                "entity": text("other", "S"),
                "type": text("other", "S"),
            },
        )
    ),
    "meta": obj(
        {
            "canonical": text("metadata", "S"),
            "version": text("metadata", "S"),
            "lastModified": text("metadata", "S"),
        }
    ),
}

TEMPLATE = template(
    template_id="parsing_templates/standards/json_resume.json",
    title="JSON Resume",
    description="Open JSON Resume schema, annotated with x-category and x-importance.",
    x_meta=X_META,
    properties=PROPERTIES,
)
