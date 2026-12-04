from pathlib import Path
from app.services.ocr_service import extract_document_text
from app.services.document_parser import parse_business_document

file_path = Path("sample_kyb_verification_document.pdf")
file_bytes = file_path.read_bytes()

text = extract_document_text(file_bytes, file_path.name)
data = parse_business_document(text)

print("\n--- STRUCTURED BUSINESS INFORMATION ---")

for key, value in data.items():
    print(f"{key}: {value}")