
import re


def extract_field(pattern, text):
    match = re.search(
        pattern,
        text,
        re.IGNORECASE | re.MULTILINE
    )

    if match:
        return match.group(1).strip()

    return None


def parse_business_document(text: str) -> dict:

    business_name = extract_field(
        r"Business name\s*:\s*(.+)",
        text
    )

    registration_number = extract_field(
        r"Registration number\s*:\s*(.+)",
        text
    )

    country = extract_field(
        r"Country\s*:\s*(.+)",
        text
    )

    email = extract_field(
        r"Contact email\s*:\s*([^\s]+)",
        text
    )

    return {
        "business_name": business_name,
        "registration_number": registration_number,
        "country": country,
        "email": email
    }
