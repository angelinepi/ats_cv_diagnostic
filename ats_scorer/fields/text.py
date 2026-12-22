import re
import unicodedata

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# at least 9 digits, allowing spaces, dots, dashes and parentheses between them
PHONE = re.compile(r"(?<!\w)\+?\(?\d[\d\s().-]{7,}\d(?!\w)")
URL = re.compile(r"(?:https?://|www\.)\S+|\b(?:linkedin|github)\.com/\S+", re.IGNORECASE)
SEPARATORS = re.compile(r"\s+[—–|@-]\s+|\s+(?:at|chez)\s+|,\s+", re.IGNORECASE)
BULLET = re.compile(r"^\s*[•▪◦*·-]\s+")


def strip_accents(text):
    return "".join(char for char in unicodedata.normalize("NFKD", text) if not unicodedata.combining(char))


def normalize(text):
    plain = strip_accents(text).lower()
    plain = re.sub(r"[^\w\s'&-]", " ", plain)
    return re.sub(r"\s+", " ", plain).strip(" -&")


def words(text):
    return re.findall(r"[^\W\d_]+", text)


def digit_count(text):
    return sum(char.isdigit() for char in text)


def has_phone(text):
    return any(digit_count(match) >= 9 for match in PHONE.findall(text))


def has_email(text):
    return bool(EMAIL.search(text))


def has_url(text):
    return bool(URL.search(text))


def contains_keyword(text, keywords):
    normalized = f" {normalize(text)} "
    return any(f" {normalize(keyword)} " in normalized for keyword in keywords)
