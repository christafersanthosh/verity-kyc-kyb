
from app.services.verification_service import compare_business_details

# Details submitted in the KYB application
application_data = {
    "business_name": "ABC Technologies Pvt Ltd",
    "registration_number": "SYNTHETIC123",
    "country": "India",
    "email": "abc@example.com"
}

# Details extracted from the uploaded document
document_data = {
    "business_name": "ABC Technologies Pvt Ltd",
    "registration_number": "WRONG12345",
    "country": "India",
    "email": "wrong@example.com"
}

result = compare_business_details(
    application_data,
    document_data
)

print("\n--- DOCUMENT VERIFICATION RESULT ---")

for field, details in result["field_results"].items():
    print(f"\n{field}:")
    print(f"Application: {details['application_value']}")
    print(f"Document: {details['document_value']}")
    print(f"Status: {details['status']}")

print("\nOverall status:", result["verification_status"])
print("Matched fields:", result["matched_fields"])
print("Total fields:", result["total_fields"])