from ..dsl import array, boolean, integer, meta, number, obj, template, text, texts

X_META = meta(
    vendor="Daxtra",
    api_version="CVX candidate schema 2.0.40 (2022-08-19), DaxJson",
    doc_urls=(
        "https://cvxdemo.daxtra.com/cvx/cvx_schema/candidate/index.html",
        "https://cvxdemo.daxtra.com/cvx/cvx_schema/candidate/2.0.40/Resume.json",
        "https://cvxdemo.daxtra.com/cvx/cvx_schema/candidate/2.0.40/List.html",
    ),
    consulted_on="2026-12-16",
    completeness="complete",
    notes=(
        "Key names follow the official DaxJson schema. The hosted service may default to an older schema "
        "(2.0.29) depending on the account. DaxML / HR-XML outputs use different names and nesting. "
        "Dates (AnyDate) are 'Present', 'notKnown' or a YYYY, YYYY-MM or YYYY-MM-DD string. "
        "Code lists (countries, currencies, degrees…) are given in descriptions instead of enums."
    ),
)


def any_date(category, importance, description=None):
    return text(category, importance, description or "'Present', 'notKnown', YYYY, YYYY-MM or YYYY-MM-DD")


def location_summary(category, importance, description=None):
    return obj(
        {
            "CountryCode": text(category, importance, "ISO 3166 (UK for GB)"),
            "Municipality": text(category, importance),
            "Region": text(category, importance),
            "AddressLine": text(category, importance),
            "PostalCode": text(category, importance),
        },
        description,
    )


def person_name_fields(category, importance):
    return {
        "FormattedName": text(category, importance),
        "Title": text(category, "S"),
        "Suffix": text(category, "S"),
        "FamilyName": text(category, importance),
        "GivenName": text(category, importance),
        "PreferredGivenName": text(category, "S"),
        "MiddleName": texts(category, "S"),
        "sex": text("other", "S", "Female or Male"),
    }


def person_name(category, importance):
    alternate = obj(person_name_fields(category, "S") | {"script": text(category, "S")}, "Name in another script")
    return obj(person_name_fields(category, importance) | {"AlternateScript": alternate})


def contact_method(category, importance):
    return obj(
        {
            "InternetWebAddress": array(
                obj({"content": text(category, "S"), "type": text(category, "S", "Web address type")})
            ),
            "InternetEmailAddress_main": text(category, importance),
            "InternetEmailAddress_alt": text(category, "S"),
            "Telephone_home": text(category, importance),
            "Telephone_work": text(category, importance),
            "Telephone_alt": text(category, "S"),
            "Telephone_mobile": text(category, importance),
            "Pager": text(category, "S"),
            "Fax": text(category, "S"),
            "PostalAddress_main": location_summary(category, "U" if importance == "E" else "S"),
            "PostalAddress_alt": location_summary(category, "S"),
        }
    )


def id_owner(category, second_key):
    return obj({"idOwner": text(category, "S"), second_key: text(category, "S")})


def salary():
    return obj(
        {
            "currency": text("other", "S", "ISO 4217"),
            "amount": number("other", "S"),
            "hiamount": number("other", "S"),
            "period": text("other", "S"),
        }
    )


def employment_history(importance):
    # ProjectHistory reuses this shape: its fields are secondary, not core work history
    core = importance
    return array(
        obj(
            {
                "StartDate": any_date("experience", core),
                "EndDate": any_date("experience", core),
                "LocationSummary": location_summary("experience", "S"),
                "InternetDomainName": text("experience", "S"),
                "EmployerOrgName": text("experience", core),
                "employerOrgType": text("experience", "S"),
                "PositionType": text("experience", "S"),
                "MonthsOfWork": integer("experience", "S"),
                "TimelineNumber": number("metadata", "S"),
                "Title": texts("experience", core, "Job title(s), at least one item"),
                "ReasonForLeaving": text("experience", "S"),
                "OrgIndustry": obj(
                    {"IndustryDescription": text("experience", "S"), "primaryIndicator": boolean("experience", "S")}
                ),
                "JobArea": text("experience", "S"),
                "JobGrade": text("experience", "S"),
                "Project": text("experience", "S"),
                "OrgName": text("experience", "S"),
                "Description": text("experience", "U" if importance == "E" else "S"),
            }
        )
    )


STRUCTURED_RESUME = obj(
    {
        "Achievements": texts("other", "S"),
        "Available": text("other", "S"),
        "Competency": array(
            obj(
                {
                    "skillLevel": integer("skills", "S"),
                    "skillUsed": obj(
                        {"value": integer("skills", "S"), "type": text("skills", "S", "Hours, Days, Weeks, Months or Years")}
                    ),
                    "skillProficiency": text("skills", "S", "EXCELLENT, GOOD, WORKING, BASIC or ADVANCED"),
                    "languageProficiency": text("languages", "S"),
                    "Grade": text("skills", "S"),
                    "skillName": text("skills", "E"),
                    "description": text("skills", "S"),
                    "auth": boolean("metadata", "S"),
                    "skillCount": integer("skills", "S"),
                    "lastUsed": any_date("skills", "S"),
                    "CompetencyId": id_owner("skills", "id"),
                    "TaxonomyId": id_owner("skills", "description"),
                    "skillAliasArray": texts("skills", "S"),
                }
            ),
            "Skills",
        ),
        "ContactMethod": contact_method("contact", "E"),
        "DOB": any_date("other", "S", "Date of birth"),
        "EducationHistory": array(
            obj(
                {
                    "StartDate": any_date("education", "U"),
                    "EndDate": any_date("education", "U"),
                    "MeasureValue": text("education", "S", "Grade / GPA"),
                    "Major": text("education", "U"),
                    "SchoolUnit": text("education", "S"),
                    "Degree": obj(
                        {
                            "degreeType": text("education", "S", "Normalized degree level"),
                            "DegreeName": text("education", "E", "The subject studied, as expressed on the diploma"),
                            "DegreeDate": any_date("education", "U"),
                        }
                    ),
                    "LocationSummary": location_summary("education", "S"),
                    "SchoolName": text("education", "U"),
                    "schoolType": text("education", "S"),
                    "Comments": text("education", "S"),
                }
            )
        ),
        "EmploymentHistory": employment_history("E"),
        "ExecutiveSummary": text("summary", "U"),
        "Hobbies": text("other", "S"),
        "LicensesAndCertifications": array(
            obj(
                {
                    "IssuingAuthority": obj(
                        {"IssuingAuthorityName": text("certifications", "S"), "countryCode": text("certifications", "S")}
                    ),
                    "Id": text("certifications", "S"),
                    "EffectiveDate": obj(
                        {
                            "ValidFrom": any_date("certifications", "S"),
                            "FirstIssuedDate": any_date("certifications", "S"),
                            "ValidTo": any_date("certifications", "S"),
                        }
                    ),
                    "LicensesOrCertificationName": text("certifications", "U"),
                    "Description": text("certifications", "S"),
                }
            )
        ),
        "Languages": array(
            obj(
                {
                    "CompetencyId": id_owner("languages", "id"),
                    "Proficiency": text("languages", "S", "NATIVE, EXCELLENT, FLUENT, ADVANCED, INTERMEDIATE or BASIC"),
                    "Speak": boolean("languages", "S"),
                    "LanguageCode": text("languages", "U", "ISO 639-1"),
                    "Write": boolean("languages", "S"),
                    "Read": boolean("languages", "S"),
                }
            )
        ),
        "lang": text("metadata", "S", "Language of the CV"),
        "LegalDocuments": array(
            obj(
                {
                    "IssueCountryCode": text("other", "S"),
                    "IssueAuthority": text("other", "S"),
                    "IssueDate": any_date("other", "S"),
                    "Number": text("other", "S"),
                    "IssueLocationSummary": location_summary("other", "S"),
                    "type": text("other", "S", "Document type, e.g. passport"),
                }
            )
        ),
        "MaritalStatus": text("other", "S"),
        "Nationality": texts("other", "S", "ISO 3166 country codes"),
        "OtherInfo": text("other", "S"),
        "PatentHistory": array(obj({"Description": text("other", "S")})),
        "PersonName": person_name("contact", "E"),
        "PlaceOfBirth": location_summary("other", "S"),
        "PoliticalStatus": text("other", "S"),
        "PreferredLocation": text("other", "S"),
        "PreferredPosition": text("other", "S"),
        "PreferredPositionType": obj(
            {"CONTRACT": boolean("other", "S"), "TEMPORARY": boolean("other", "S"), "PERMANENT": boolean("other", "S")}
        ),
        "PreferredTypeOfHours": obj({"FULLTIME": boolean("other", "S"), "PARTTIME": boolean("other", "S")}),
        "ProjectHistory": employment_history("S"),
        "PublicationHistory": array(
            obj(
                {
                    "Comments": text("other", "S"),
                    "content": texts("other", "S"),
                    "Issue": text("other", "S"),
                    "JournalOrSerialName": text("other", "S"),
                    "Volume": text("other", "S"),
                    "PageNumber": text("other", "S"),
                    "Name": array(obj({"FormattedName": text("other", "S"), "role": text("other", "S")})),
                    "Title": texts("other", "S"),
                    "PublicationDate": text("other", "S", "YYYY"),
                }
            )
        ),
        "Race": text("other", "S"),
        "References": array(
            obj(
                {
                    "CompanyName": text("other", "S"),
                    "PersonName": person_name("other", "S"),
                    "ContactMethod": contact_method("other", "S"),
                    "PositionTitle": text("other", "S"),
                }
            )
        ),
        "RegisteredResidence": location_summary("other", "S"),
        "Religion": text("other", "S"),
        "RevisionDate": any_date("metadata", "S"),
        "Salary_desired": salary(),
        "Salary_current": salary(),
        "UserFields": array(
            obj(
                {
                    "FieldName": text("metadata", "S"),
                    "Label": text("metadata", "S"),
                    "Type": text("metadata", "S"),
                    "Value": text("metadata", "S"),
                }
            )
        ),
        "WillRelocate": boolean("other", "S"),
    }
)


def experience_summary():
    management_levels = ("Management", "SeniorManagement", "MidLevelManagement", "LowLevelManagement")
    # one Years/Months pair per management level, e.g. TotalMonthsOfMidLevelManagementWorkExperience
    totals = {
        f"Total{unit}Of{level}WorkExperience": number("experience", "S")
        for level in management_levels
        for unit in ("Years", "Months")
    }
    return obj(
        totals
        | {
            "TotalMonthsOfWorkExperience": number("experience", "S"),
            "TotalYearsOfWorkExperience": number("experience", "S"),
            "HighestEducationalLevel": text("education", "S"),
            "ExecutiveBrief": text("summary", "S"),
            "ManagementRecord": text("experience", "S"),
        },
        "Values computed by the parser",
    )


RESUME = obj(
    {
        "StructuredResume": STRUCTURED_RESUME,
        "src": text("metadata", "S"),
        "TextResume": text("metadata", "S", "Plain text of the CV"),
        "TextZones": array(obj({"Header": text("metadata", "S"), "content": text("metadata", "S")})),
        "ExperienceSummary": experience_summary(),
        "CandidateLocation": obj(
            {"Latitude": number("metadata", "S"), "Longitude": number("metadata", "S"), "Region": text("contact", "S")}
        ),
        "EmailTrackingData": obj(
            {
                "RecipientsEmail": text("metadata", "S"),
                "EmailDate": text("metadata", "S"),
                "SendersEmail": text("metadata", "S"),
                "EmailSubject": text("metadata", "S"),
            }
        ),
        "FileStruct": obj(
            {
                "attachment": array(
                    obj(
                        {
                            key: text("metadata", "S")
                            for key in (
                                "cat_score",
                                "best_cat",
                                "conv_msg",
                                "conv",
                                "main_cv",
                                "mime",
                                "lang",
                                "fname",
                                "content",
                                "is_email_body",
                                "doc_type",
                                "ftype",
                            )
                        }
                    )
                ),
                "filename": text("metadata", "S"),
                "picture": obj(
                    {
                        key: text("metadata", "S")
                        for key in ("content-disposition", "content", "content-transfer-encoding", "content-type")
                    }
                ),
            }
        ),
        "ParserInfo": obj(
            {
                "ConverterRelease": text("metadata", "S"),
                "ParserConfiguration": text("metadata", "S"),
                "ParserRelease": text("metadata", "S"),
                "ParserReleaseDate": any_date("metadata", "S"),
                "ConverterReleaseDate": any_date("metadata", "S"),
                "ParserSchema": text("metadata", "S"),
            }
        ),
    }
)

TEMPLATE = template(
    template_id="parsing_templates/parsers/daxtra.json",
    title="Daxtra CVX — Resume (DaxJson 2.0.40)",
    description="Output of the Daxtra CVX resume parser in DaxJson format.",
    x_meta=X_META,
    properties={"Resume": RESUME},
)
