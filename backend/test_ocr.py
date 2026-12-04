
from pathlib import Path
from app.services.ocr_service import extract_document_text

print("Starting OCR test...")

file_path = Path("sample_kyb_verification_document.pdf")

if not file_path.exists():
    print("ERROR: Sample PDF not found!")
else:
    print("PDF found. Processing...")

    file_bytes = file_path.read_bytes()

    text = extract_document_text(
        file_bytes,
        file_path.name
    )

    print("\n--- EXTRACTED DOCUMENT TEXT ---\n")
    print(text)

    print("\nOCR test completed!")
