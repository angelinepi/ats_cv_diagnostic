from .dates import has_date, is_date_line
from .text import BULLET, SEPARATORS, contains_keyword, has_email, has_phone, has_url, words

NAME_WORDS = (2, 4)
DESCRIPTION_MIN_WORDS = 8


def texts(lines):
    return [line.text for line in lines]


def is_contact_detail(text):
    return has_email(text) or has_phone(text) or has_url(text)


def looks_like_name(text):
    low, high = NAME_WORDS
    tokens = text.split()
    return low <= len(tokens) <= high and len(words(text)) == len(tokens) and not is_contact_detail(text)


def name_found(contact_texts):
    return bool(contact_texts) and looks_like_name(contact_texts[0])


def location_found(contact_texts, months):
    # an address line: any contact-block line, other than the name and contact details, with a comma or a number
    candidates = [
        text
        for text in contact_texts[1:]
        if not is_contact_detail(text) and not has_date(text, months) and len(words(text)) >= 2
    ]
    return any("," in text or any(char.isdigit() for char in text) for text in candidates)


def entry_lines(section_texts, months, present_words):
    return [
        text
        for text in section_texts
        if not is_date_line(text, months, present_words) and not BULLET.match(text) and len(text.split()) <= 12
    ]


def title_and_employer(section_texts, months, present_words):
    headers = entry_lines(section_texts, months, present_words)
    # "Cartographer — Cloud Kingdoms Institute", "Pilot at Brumeville Balloons", "Cartographer, Cloud Kingdoms Institute"
    pairs = [SEPARATORS.split(text, maxsplit=1) for text in headers]
    both = any(len(pair) == 2 and all(piece.strip() for piece in pair) for pair in pairs)
    return {"job_title": bool(headers), "employer": both}


def description_found(section_texts):
    return any(BULLET.match(text) or len(text.split()) >= DESCRIPTION_MIN_WORDS for text in section_texts)


def experience_fields(section_texts, months, present_words):
    return title_and_employer(section_texts, months, present_words) | {
        "experience_dates": any(has_date(text, months) for text in section_texts),
        "job_description": description_found(section_texts),
    }


def education_fields(section_texts, keywords):
    return {
        "degree": any(contains_keyword(text, keywords["degree"]) for text in section_texts),
        "school": any(contains_keyword(text, keywords["school"]) for text in section_texts),
        "education_dates": any(has_date(text, keywords["months"]) for text in section_texts),
    }


def extract_fields(sections, lines, keywords):
    months, present_words = keywords["months"], keywords["present"]
    contact_texts = texts(sections.contact)
    all_texts = texts(lines)
    section = {name: texts(section_lines) for name, section_lines in sections.named.items()}
    flags = (
        {
            "name": name_found(contact_texts),
            "email": any(has_email(text) for text in all_texts),
            "phone": any(has_phone(text) for text in all_texts),
            "location": location_found(contact_texts, months),
            "website": any(has_url(text) for text in all_texts),
            "summary": bool(section.get("summary")),
            "skills": bool(section.get("skills")),
            "languages": bool(section.get("languages")),
            "certifications": bool(section.get("certifications")),
        }
        | experience_fields(section.get("experience", []), months, present_words)
        | education_fields(section.get("education", []), keywords)
    )
    return frozenset(field for field, found in flags.items() if found)
