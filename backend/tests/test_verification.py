
from app.services.verification_service import compare_business_details


def test_all_fields_match():
    application = {
        "business_name": "ABC Technologies Pvt Ltd",
        "registration_number": "SYNTHETIC123",
        "country": "India",
        "email": "abc@example.com"
    }

    document = application.copy()

    result = compare_business_details(application, document)

    assert result["matched_fields"] == 4
    assert result["total_fields"] == 4
    assert result["verification_status"] == "matched"


def test_registration_number_mismatch():
    application = {
        "business_name": "ABC Technologies Pvt Ltd",
        "registration_number": "SYNTHETIC123",
        "country": "India",
        "email": "abc@example.com"
    }

    document = application.copy()
    document["registration_number"] = "WRONG12345"

    result = compare_business_details(application, document)

    assert result["field_results"]["registration_number"]["status"] == "mismatch"
    assert result["matched_fields"] == 3
    assert result["verification_status"] == "review_required"


def test_email_mismatch():
    application = {
        "business_name": "ABC Technologies Pvt Ltd",
        "registration_number": "SYNTHETIC123",
        "country": "India",
        "email": "abc@example.com"
    }

    document = application.copy()
    document["email"] = "wrong@example.com"

    result = compare_business_details(application, document)

    assert result["field_results"]["email"]["status"] == "mismatch"
    assert result["matched_fields"] == 3
    assert result["verification_status"] == "review_required"


def test_missing_document_information():
    application = {
        "business_name": "ABC Technologies Pvt Ltd",
        "registration_number": "SYNTHETIC123",
        "country": "India",
        "email": "abc@example.com"
    }

    document = application.copy()
    document["email"] = None

    result = compare_business_details(application, document)

    assert result["field_results"]["email"]["status"] == "missing"
    assert result["matched_fields"] == 3
    assert result["verification_status"] == "review_required"
