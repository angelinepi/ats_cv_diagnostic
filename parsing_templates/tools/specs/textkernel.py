from ..dsl import array, boolean, integer, meta, number, obj, template, text, texts

X_META = meta(
    vendor="Textkernel (formerly Sovren)",
    api_version="Tx Platform v10 — POST /v10/parser/resume",
    doc_urls=(
        "https://developer.textkernel.com/tx-platform/v10/resume-parser/api/",
        "https://developer.textkernel.com/tx-platform/v10/overview/",
    ),
    consulted_on="2026-12-16",
    completeness="complete",
    notes=(
        "Describes Value.ResumeData. Left out: the response envelope (Info, Conversions, "
        "ParsingMetadata…), RedactedResumeData (same shape as ResumeData) and the deprecated SkillsData block. "
        "CoverLetter and Positions[].Bullets appear only in the doc's sample JSON, not in the property list."
    ),
)


def date(category, importance, description=None):
    return obj(
        {
            "Date": text(category, importance, "ISO 8601 yyyy-MM-dd; a missing day or month defaults to 01"),
            "IsCurrentDate": boolean(category, importance, "True when the CV says 'present' / 'current'"),
            "FoundYear": boolean("metadata", "S"),
            "FoundMonth": boolean("metadata", "S"),
            "FoundDay": boolean("metadata", "S"),
        },
        description,
    )


def location(category, importance):
    return obj(
        {
            "CountryCode": text(category, importance, "ISO 3166-1 alpha-2"),
            "PostalCode": text(category, importance),
            "Regions": texts(category, importance),
            "Municipality": text(category, importance),
            "StreetAddressLines": texts(category, importance),
            "GeoCoordinates": obj(
                {
                    "Latitude": number("metadata", "S"),
                    "Longitude": number("metadata", "S"),
                    "Source": text("metadata", "S", "Geocoding provider, e.g. Google, Bing"),
                },
                "Only present when geocoding was requested",
            ),
        },
        "Address as found; not standardized by the parser",
    )


def raw_normalized(category, importance, description=None):
    return obj(
        {
            "Raw": text(category, importance, "As written in the CV"),
            "Normalized": text(category, "S", "Normalized form"),
        },
        description,
    )


def code_description(category):
    return obj({"Code": text(category, "S"), "Description": text(category, "S")})


def person_name(category, importance):
    return obj(
        {
            "FormattedName": text(category, importance, "Full name in a standard format"),
            "Prefix": text(category, "S", "e.g. Dr."),
            "GivenName": text(category, importance),
            "Moniker": text(category, "S", "Preferred name / nickname, rarely populated"),
            "MiddleName": text(category, "S"),
            "FamilyName": text(category, importance),
            "Suffix": text(category, "S", "e.g. Jr., III"),
        }
    )


def web_addresses(category):
    return array(
        obj(
            {
                "Address": text(category, "S", "URL or username"),
                "Type": text(category, "S", "PersonalWebsite, LinkedIn, GitHub, Twitter, … or Unknown"),
            }
        )
    )


def degree():
    return obj(
        {
            "Name": raw_normalized("education", "E", "Degree name; Normalized is deprecated"),
            "NormalizedLocal": code_description("education"),
            "NormalizedInternational": code_description("education"),
            "Type": text("education", "S", "DEPRECATED — degree level, e.g. bachelors, masters"),
        }
    )


def salary():
    return obj({"Currency": text("other", "S", "ISO 4217, e.g. USD"), "Amount": number("other", "S", "Usually yearly")})


def found_in():
    return array(obj({"SectionType": text("metadata", "S"), "Id": text("metadata", "S")}))


def value_wrapper(leaf_node):
    return obj({"Value": leaf_node})


def profession_code(code_leaf, versioned=False):
    fields = {"CodeId": code_leaf("experience", "S"), "Description": text("experience", "S")}
    return obj({"Version": text("experience", "S")} | fields if versioned else fields)


def normalized_profession():
    return obj(
        {
            "Profession": profession_code(integer),
            "Group": profession_code(integer),
            "Class": profession_code(integer),
            "ISCO": profession_code(integer, versioned=True),
            "ONET": profession_code(text, versioned=True),
            "Confidence": number("metadata", "S", "Documented as 'Description', named 'Confidence' in the sample"),
        },
        "Only for the 3 most recent positions, when profession normalization is enabled",
    )


CONTACT_INFORMATION = obj(
    {
        "CandidateName": person_name("contact", "E"),
        "Telephones": array(
            obj(
                {
                    "Raw": text("contact", "E", "As written in the CV"),
                    "Normalized": text("contact", "S"),
                    "InternationalCountryCode": text("contact", "S"),
                    "AreaCityCode": text("contact", "S"),
                    "SubscriberNumber": text("contact", "S"),
                }
            ),
            "Mobile numbers are listed first",
        ),
        "EmailAddresses": texts("contact", "E"),
        "Location": location("contact", "U"),
        "WebAddresses": web_addresses("contact"),
    }
)

PERSONAL_ATTRIBUTES = obj(
    {
        "Availability": text("other", "S"),
        "Birthplace": text("other", "S"),
        "CurrentLocation": text("contact", "U"),
        "CurrentSalary": salary(),
        "DateOfBirth": date("other", "S"),
        "DrivingLicense": text("other", "S"),
        "FamilyComposition": text("other", "S"),
        "FathersName": text("other", "S"),
        "Gender": text("other", "S"),
        "HukouCity": text("other", "S", "Chinese CVs only"),
        "HukouArea": text("other", "S", "Chinese CVs only"),
        "MaritalStatus": text("other", "S"),
        "MothersMaidenName": text("other", "S"),
        "MotherTongue": text("languages", "U"),
        "NationalIdentities": array(obj({"Number": text("other", "S"), "Phrase": text("other", "S")})),
        "Nationality": text("other", "S"),
        "NationalityCountryCode": text("other", "S", "ISO 3166-1 alpha-2"),
        "PassportNumber": text("other", "S"),
        "PreferredLocation": text("other", "S"),
        "RequiredSalary": salary(),
        "VisaStatus": text("other", "S"),
        "WillingToRelocate": text("other", "S"),
    }
)

EDUCATION = obj(
    {
        "HighestDegree": degree(),
        "EducationDetails": array(
            obj(
                {
                    "Id": text("metadata", "S", "EDU-1, EDU-2, …"),
                    "Text": text("education", "S", "Raw text of the entry"),
                    "SchoolName": raw_normalized("education", "U"),
                    "SchoolType": text("education", "S", "e.g. highschool, college, university"),
                    "Location": location("education", "S"),
                    "Degree": degree(),
                    "Majors": texts("education", "U"),
                    "Minors": texts("education", "S"),
                    "GPA": obj(
                        {
                            "Score": text("education", "S"),
                            "ScoringSystem": text("education", "S"),
                            "MaxScore": text("education", "S"),
                            "MinimumScore": text("education", "S"),
                            "NormalizedScore": number("education", "S", "0.0 to 1.0, 1.0 is best"),
                        }
                    ),
                    "LastEducationDate": date("education", "S", "DEPRECATED — use EndDate"),
                    "StartDate": date("education", "U"),
                    "EndDate": date("education", "U"),
                    "Graduated": value_wrapper(boolean("education", "S")),
                }
            )
        ),
    }
)

EMPLOYMENT_HISTORY = obj(
    {
        "ExperienceSummary": obj(
            {
                "Description": text("summary", "S", "Generated by the parser"),
                "MonthsOfWorkExperience": integer("experience", "S", "Computed from date ranges"),
                "MonthsOfManagementExperience": integer("experience", "S"),
                "ExecutiveType": text("experience", "S"),
                "AverageMonthsPerEmployer": integer("experience", "S"),
                "FulltimeDirectHirePredictiveIndex": integer("experience", "S", "0-100"),
                "ManagementStory": text("experience", "S"),
                "CurrentManagementLevel": text("experience", "S"),
                "ManagementScore": integer("experience", "S"),
                "AttentionNeeded": text("metadata", "S"),
            },
            "Values computed by the parser",
        ),
        "Positions": array(
            obj(
                {
                    "Id": text("metadata", "S", "POS-1, POS-2, …"),
                    "Employer": obj(
                        {
                            "Name": obj(
                                {
                                    "Raw": text("experience", "E", "As written in the CV"),
                                    "Normalized": text("experience", "S"),
                                    "Probability": text("metadata", "S", "VeryUnlikely, Unlikely, Probable, Confident"),
                                }
                            ),
                            "OtherFoundName": raw_normalized("experience", "S"),
                            "Location": location("experience", "S"),
                        }
                    ),
                    "RelatedToByDates": texts("metadata", "S", "Ids of positions with overlapping dates"),
                    "RelatedToByCompanyName": texts("metadata", "S", "Ids of positions with the same employer"),
                    "IsSelfEmployed": boolean("experience", "S"),
                    "IsCurrent": boolean("experience", "E"),
                    "JobTitle": obj(
                        {
                            "Raw": text("experience", "E", "As written in the CV"),
                            "Normalized": text("experience", "S", "DEPRECATED"),
                            "Probability": text("metadata", "S"),
                            "Variations": texts("experience", "S", "DEPRECATED"),
                        }
                    ),
                    "StartDate": date("experience", "E"),
                    "EndDate": date("experience", "E", "A missing day/month gives YYYY-12-31"),
                    "NumberEmployeesSupervised": value_wrapper(integer("experience", "S")),
                    "JobType": text("experience", "S", "directHire, contract, temp, volunteer, internship"),
                    "TaxonomyName": text("experience", "S", "DEPRECATED"),
                    "SubTaxonomyName": text("experience", "S", "DEPRECATED"),
                    "JobLevel": text("experience", "S"),
                    "TaxonomyPercentage": integer("experience", "S", "DEPRECATED"),
                    "Description": text("experience", "U", "Job description"),
                    "Bullets": array(
                        obj({"Type": text("experience", "S"), "Text": text("experience", "S")}),
                        "Only in the doc's sample JSON",
                    ),
                    "NormalizedProfession": normalized_profession(),
                }
            )
        ),
    }
)


def skill(raw):
    base = {
        "Name": text("skills", "E"),
        "FoundIn": found_in(),
        "MonthsExperience": value_wrapper(integer("skills", "S")),
        "LastUsed": value_wrapper(text("skills", "S", "ISO date")),
    }
    normalized_only = {
        "Type": text("skills", "S", "Professional, IT or Soft"),
        "Id": text("skills", "S", "Taxonomy id"),
        "RawSkills": texts("skills", "S"),
    }
    return obj(base if raw else base | normalized_only)


SKILLS = obj(
    {
        "Raw": array(skill(raw=True), "Skills as written in the CV"),
        "Normalized": array(skill(raw=False), "Only with SkillsSettings.Normalize = true"),
        "RelatedProfessionClasses": array(
            obj(
                {
                    "Name": text("skills", "S"),
                    "Id": text("skills", "S"),
                    "Percent": integer("skills", "S"),
                    "Groups": array(
                        obj(
                            {
                                "Name": text("skills", "S"),
                                "Id": text("skills", "S"),
                                "Percent": integer("skills", "S"),
                                "NormalizedSkills": texts("skills", "S"),
                            }
                        )
                    ),
                }
            ),
            "Only with SkillsSettings.Normalize = true",
        ),
    },
    "Skills taxonomy V2 output",
)

RESUME_METADATA = obj(
    {
        "PlainText": text("metadata", "S", "Full text extracted from the document"),
        "DocumentLanguage": text("metadata", "S", "ISO 639-1, 'iv' if unknown"),
        "DocumentCulture": text("metadata", "S", "e.g. en-US"),
        "ParserSettings": text("metadata", "S"),
        "DocumentLastModified": text("metadata", "S"),
        "FoundSections": array(
            obj(
                {
                    "FirstLineNumber": integer("metadata", "S"),
                    "LastLineNumber": integer("metadata", "S"),
                    "SectionType": text("metadata", "S", "WORK_HISTORY, EDUCATION, SKILLS, …"),
                    "HeaderTextFound": text("metadata", "S", "'CALCULATED' when there was no header"),
                }
            )
        ),
        "ResumeQuality": array(
            obj(
                {
                    "Level": text("metadata", "S"),
                    "Findings": array(
                        obj(
                            {
                                "QualityCode": text("metadata", "S"),
                                "Identifiers": array(
                                    obj({"SectionType": text("metadata", "S"), "Id": text("metadata", "S")}),
                                    "Named 'SectionIdentifiers' in the doc's sample",
                                ),
                                "Message": text("metadata", "S"),
                            }
                        )
                    ),
                }
            ),
            "Quality issues detected by the parser",
        ),
        "ReservedData": obj(
            {
                "Phones": texts("metadata", "S"),
                "Names": texts("metadata", "S"),
                "EmailAddresses": texts("metadata", "S"),
                "Urls": texts("metadata", "S"),
                "OtherData": texts("metadata", "S"),
            }
        ),
    }
)

PROPERTIES = {
    "ContactInformation": CONTACT_INFORMATION,
    "ProfessionalSummary": text("summary", "U"),
    "Objective": text("summary", "U"),
    "CoverLetter": text("other", "S", "Only in the doc's sample JSON"),
    "PersonalAttributes": PERSONAL_ATTRIBUTES,
    "Education": EDUCATION,
    "EmploymentHistory": EMPLOYMENT_HISTORY,
    "Skills": SKILLS,
    "Certifications": array(
        obj(
            {
                "Name": text("certifications", "U"),
                "MatchedFromList": boolean("metadata", "S"),
                "IsVariation": boolean("metadata", "S"),
            }
        )
    ),
    "Licenses": array(
        obj({"Name": text("certifications", "U"), "MatchedFromList": boolean("metadata", "S")}),
        "Professional licenses (not driving licenses)",
    ),
    "Associations": array(
        obj(
            {
                "Organization": text("other", "S"),
                "Role": text("other", "S"),
                "FoundInContext": text("metadata", "S"),
            }
        )
    ),
    "LanguageCompetencies": array(
        obj(
            {
                "Language": text("languages", "U"),
                "LanguageCode": text("languages", "S", "ISO 639-1"),
                "FoundInContext": text("metadata", "S"),
            }
        )
    ),
    "MilitaryExperience": array(
        obj(
            {
                "Country": text("experience", "S"),
                "Service": obj(
                    {
                        "Name": text("experience", "S"),
                        "Branch": text("experience", "S"),
                        "Rank": text("experience", "S"),
                    }
                ),
                "StartDate": date("experience", "S"),
                "EndDate": date("experience", "S"),
                "FoundInContext": text("metadata", "S"),
            }
        )
    ),
    "SecurityCredentials": array(obj({"Name": text("certifications", "S"), "FoundInContext": text("metadata", "S")})),
    "References": array(
        obj(
            {
                "ReferenceName": person_name("other", "S"),
                "Title": text("other", "S"),
                "Company": text("other", "S"),
                "Location": location("other", "S"),
                "Telephones": array(obj({"Raw": text("other", "S"), "Normalized": text("other", "S")})),
                "EmailAddresses": texts("other", "S"),
                "WebAddresses": web_addresses("other"),
            }
        )
    ),
    "Achievements": texts("other", "S"),
    "Training": obj(
        {
            "Text": text("education", "S"),
            "Trainings": array(
                obj(
                    {
                        "Text": text("education", "S"),
                        "Entity": text("education", "S", "School or company"),
                        "Qualifications": texts("education", "S"),
                        "StartDate": date("education", "S"),
                        "EndDate": date("education", "S"),
                    }
                )
            ),
        }
    ),
    "Hobbies": text("other", "S"),
    "Patents": text("other", "S"),
    "Publications": text("other", "S"),
    "SpeakingEngagements": text("other", "S"),
    "ResumeMetadata": RESUME_METADATA,
    "UserDefinedTags": texts("metadata", "S"),
}

TEMPLATE = template(
    template_id="parsing_templates/parsers/textkernel.json",
    title="Textkernel Tx v10 — ResumeData",
    description="Output of the Textkernel resume parser (Value.ResumeData).",
    x_meta=X_META,
    properties=PROPERTIES,
)
