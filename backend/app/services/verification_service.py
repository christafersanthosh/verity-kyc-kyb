
def compare_business_details(application_data: dict, document_data: dict) -> dict:
    """
    Compare business information submitted in an application
    with information extracted from an uploaded document.
    """

    fields = [
        "business_name",
        "registration_number",
        "country",
        "email"
    ]

    results = {}

    for field in fields:
        application_value = application_data.get(field)
        document_value = document_data.get(field)

        if not application_value or not document_value:
            status = "missing"
        elif str(application_value).strip().casefold() == str(document_value).strip().casefold():
            status = "match"
        else:
            status = "mismatch"

        results[field] = {
            "application_value": application_value,
            "document_value": document_value,
            "status": status
        }

    matched = sum(
        1 for result in results.values()
        if result["status"] == "match"
    )

    return {
        "field_results": results,
        "matched_fields": matched,
        "total_fields": len(fields),
        "verification_status": (
            "matched" if matched == len(fields)
            else "review_required"
        )
    }