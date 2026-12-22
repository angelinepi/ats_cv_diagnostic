from ..dsl import array, meta, number, obj, template, text, texts

X_META = meta(
    vendor="RChilli",
    api_version="Resume Parser 8.0.0 (JSON)",
    doc_urls=(
        "https://docs.rchilli.com/kc/c_RChilli_resume_parser_fields",
        "https://download.rchilli.com/v8/MigrationDocument/Migration7.0_to_8.0.html",
        "https://docs.rchilli.com/kc/c_RChilli_resume_parser_config_data_field",
    ),
    consulted_on="2026-12-16",
    completeness="partial",
    notes=(
        "No typed schema is published: types are inferred from the 8.0 sample in the migration document, "
        "and fields listed only in the field table are typed as string. The migration document is dated 2019; "
        "no newer schema was found. Some blocks (certification, publication, achievement details, formatted "
        "phone/address) are disabled by default and absent from the output until enabled. "
        "Dates are DD/MM/YYYY strings by default."
    ),
)


def country_code(category):
    return obj(
        {
            "IsoAlpha2": text(category, "S"),
            "IsoAlpha3": text(category, "S"),
            "UNCode": text(category, "S"),
        }
    )


def location_fields(category, importance):
    return {
        "City": text(category, importance),
        "State": text(category, importance),
        "StateIsoCode": text(category, "S"),
        "Country": text(category, importance),
        "CountryCode": country_code(category),
    }


def location(category, importance):
    return obj(location_fields(category, importance))


def named(category, importance, name_key, extra=None):
    return obj(
        {
            name_key: text(category, importance),
            "FormattedName": text(category, "S", "Normalized form"),
        }
        | (extra or {})
        | {"ConfidenceScore": number("metadata", "S")}
    )


def salary():
    return obj(
        {
            "Amount": text("other", "S"),
            "Symbol": text("other", "S"),
            "Currency": text("other", "S"),
            "Unit": text("other", "S"),
            "Text": text("other", "S"),
        }
    )


def institution(importance):
    return obj(
        {
            "Name": text("education", importance),
            "Type": text("education", "S"),
            "ConfidenceScore": number("metadata", "S"),
            "Location": location("education", "S"),
        }
    )


PROPERTIES = {
    "ResumeFileName": text("metadata", "S"),
    "ResumeLanguage": obj({"Language": text("metadata", "S"), "LanguageCode": text("metadata", "S")}),
    "ParsingDate": text("metadata", "S"),
    "ResumeCountry": obj(
        {
            "Country": text("metadata", "S"),
            "Evidence": text("metadata", "S"),
            "CountryCode": country_code("metadata"),
        }
    ),
    "Name": obj(
        {
            "FullName": text("contact", "E"),
            "TitleName": text("contact", "S"),
            "FirstName": text("contact", "E"),
            "MiddleName": text("contact", "S"),
            "LastName": text("contact", "E"),
            "FormattedName": text("contact", "S"),
            "ConfidenceScore": number("metadata", "S"),
        }
    ),
    "DateOfBirth": text("other", "S"),
    "Gender": text("other", "S"),
    "FatherName": text("other", "S"),
    "MotherName": text("other", "S"),
    "MaritalStatus": text("other", "S"),
    "Nationality": text("other", "S"),
    "LanguageKnown": array(obj({"Language": text("languages", "U"), "LanguageCode": text("languages", "S")})),
    "UniqueID": text("other", "S"),
    "LicenseNo": text("other", "S"),
    "PassportDetail": obj(
        {
            "PassportNumber": text("other", "S"),
            "DateOfExpiry": text("other", "S"),
            "DateOfIssue": text("other", "S"),
            "PlaceOfIssue": text("other", "S"),
        }
    ),
    "PanNo": text("other", "S", "Indian tax id"),
    "VisaStatus": text("other", "S"),
    "Email": array(obj({"EmailAddress": text("contact", "E"), "ConfidenceScore": number("metadata", "S")})),
    "PhoneNumber": array(
        obj(
            {
                "Number": text("contact", "E"),
                "ISDCode": text("contact", "S"),
                "OriginalNumber": text("contact", "S", "As written in the CV"),
                "FormattedNumber": text("contact", "S"),
                "Type": text("contact", "S"),
                "ConfidenceScore": number("metadata", "S"),
            }
        )
    ),
    "WebSite": array(obj({"Type": text("contact", "S"), "Url": text("contact", "S")})),
    "Address": array(
        obj(
            {"Street": text("contact", "U")}
            | location_fields("contact", "U")
            | {
                "ZipCode": text("contact", "U"),
                "FormattedAddress": text("contact", "S", "One-line address, only when enabled"),
                "Type": text("contact", "S"),
                "ConfidenceScore": number("metadata", "S"),
            }
        )
    ),
    "Category": text("experience", "S", "Industry category inferred by the parser"),
    "SubCategory": text("experience", "S"),
    "CurrentSalary": salary(),
    "ExpectedSalary": salary(),
    "Qualification": text("education", "S", "Raw education section"),
    "SegregatedQualification": array(
        obj(
            {
                "Institution": institution("U"),
                "SubInstitution": institution("S"),
                "Degree": obj(
                    {
                        "DegreeName": text("education", "E"),
                        "NormalizeDegree": text("education", "S"),
                        "Specialization": texts("education", "U"),
                        "ConfidenceScore": number("metadata", "S"),
                    }
                ),
                "FormattedDegreePeriod": text("education", "S"),
                "StartDate": text("education", "U"),
                "EndDate": text("education", "U"),
                "Aggregate": obj({"Value": text("education", "S"), "MeasureType": text("education", "S")}),
            }
        )
    ),
    "Certification": text("certifications", "S", "Raw certification section"),
    "SegregatedCertification": array(
        obj(
            {
                "CertificationTitle": text("certifications", "U"),
                "Authority": text("certifications", "S"),
                "CertificationCode": text("certifications", "S"),
                "IsExpiry": text("certifications", "S"),
                "StartDate": text("certifications", "S"),
                "EndDate": text("certifications", "S"),
                "CertificationUrl": text("certifications", "S"),
            }
        ),
        "Disabled by default",
    ),
    "SkillBlock": text("skills", "S", "Raw skills section"),
    "SkillKeywords": text("skills", "S", "Comma-separated list"),
    "SegregatedSkill": array(
        obj(
            {
                "Skill": text("skills", "E"),
                "Type": text("skills", "S"),
                "Evidence": text("skills", "S"),
                "LastUsed": text("skills", "S"),
                "ExperienceInMonths": number("skills", "S"),
                "FormattedName": text("skills", "S"),
                "Alias": text("skills", "S"),
                "Ontology": text("skills", "S"),
            }
        )
    ),
    "Experience": text("experience", "S", "Raw work history section"),
    "SegregatedExperience": array(
        obj(
            {
                "Employer": named("experience", "E", "EmployerName"),
                "JobProfile": named(
                    "experience",
                    "E",
                    "Title",
                    {
                        "Alias": text("experience", "S"),
                        "RelatedSkills": array(
                            obj({"Skill": text("skills", "S"), "ProficiencyLevel": text("skills", "S")})
                        ),
                    },
                ),
                "Location": location("experience", "S"),
                "JobPeriod": text("experience", "S"),
                "FormattedJobPeriod": text("experience", "S"),
                "StartDate": text("experience", "E"),
                "EndDate": text("experience", "E"),
                "IsCurrentEmployer": text("experience", "E", "'true' / 'false' as a string"),
                "JobDescription": text("experience", "U"),
                "Projects": array(
                    obj(
                        {
                            "UsedSkills": text("experience", "S"),
                            "ProjectName": text("experience", "S"),
                            "TeamSize": text("experience", "S"),
                        }
                    )
                ),
            }
        )
    ),
    "Publication": text("other", "S", "Raw publications section"),
    "SegregatedPublication": array(
        obj(
            {
                key: text("other", "S")
                for key in ("PublicationTitle", "Publisher", "PublicationNumber", "PublicationUrl", "Authors", "Description")
            }
        ),
        "Disabled by default",
    ),
    "Achievements": text("other", "S", "Raw achievements section"),
    "SegregatedAchievement": array(
        obj({key: text("other", "S") for key in ("AwardTitle", "Issuer", "AssociatedWith", "IssuingDate", "Description")}),
        "Disabled by default",
    ),
    "CurrentLocation": array(location("contact", "U")),
    "PreferredLocation": array(location("other", "S")),
    "Summary": text("summary", "U"),
    "ExecutiveSummary": text("summary", "S"),
    "ManagementSummary": text("summary", "S"),
    "Coverletter": text("other", "S"),
    "Availability": text("other", "S"),
    "Hobbies": text("other", "S"),
    "Objectives": text("summary", "U"),
    "References": text("other", "S"),
    "DetailResume": text("metadata", "S", "Full plain text of the CV"),
    "HtmlResume": text("metadata", "S"),
    "CandidateImage": obj(
        {"CandidateImageData": text("metadata", "S", "Base64"), "CandidateImageFormat": text("metadata", "S")}
    ),
    "TemplateOutput": obj(
        {"TemplateOutputFileName": text("metadata", "S"), "TemplateOutputData": text("metadata", "S", "Base64")}
    ),
    "ApiInfo": obj({key: text("metadata", "S") for key in ("Metered", "CreditLeft", "AccountExpiryDate", "BuildVersion")}),
}

TEMPLATE = template(
    template_id="parsing_templates/parsers/rchilli.json",
    title="RChilli Resume Parser 8.0 — ResumeParserData",
    description="Output of the RChilli resume parser (ResumeParserData object).",
    x_meta=X_META,
    properties={"ResumeParserData": obj(PROPERTIES)},
)
