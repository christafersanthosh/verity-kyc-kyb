import os
import pytesseract
import pymupdf

from PIL import Image
from pathlib import Path
from io import BytesIO


# ==========================================
# 1. TESSERACT CONFIGURATION
# ==========================================

# Use a custom Tesseract path if provided in environment variables.
# Otherwise, pytesseract will search for Tesseract in the system PATH.

tesseract_cmd = os.getenv("TESSERACT_CMD")

if tesseract_cmd:
    pytesseract.pytesseract.tesseract_cmd = tesseract_cmd


# ==========================================
# 2. EXTRACT TEXT FROM IMAGE
# ==========================================

def extract_text_from_image(file_bytes: bytes) -> str:
    """
    Extract text from PNG, JPG and JPEG images.
    """

    try:
        image = Image.open(BytesIO(file_bytes))

        # Convert image to RGB
        image = image.convert("RGB")

        # Perform OCR
        extracted_text = pytesseract.image_to_string(
            image,
            lang="eng"
        )

        return extracted_text.strip()

    except Exception as error:
        raise ValueError(
            f"Image OCR failed: {str(error)}"
        ) from error


# ==========================================
# 3. EXTRACT TEXT FROM PDF
# ==========================================

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Convert PDF pages into images and extract text using OCR.
    """

    document = None

    try:
        document = pymupdf.open(
            stream=file_bytes,
            filetype="pdf"
        )

        extracted_pages = []

        for page_number, page in enumerate(document, start=1):

            # Convert PDF page into high-resolution image
            pix = page.get_pixmap(
                matrix=pymupdf.Matrix(2, 2),
                alpha=False
            )

            # Convert image bytes into PIL image
            image = Image.open(
                BytesIO(pix.tobytes("png"))
            )

            # Extract text using Tesseract
            text = pytesseract.image_to_string(
                image,
                lang="eng"
            )

            extracted_pages.append(
                f"--- Page {page_number} ---\n{text.strip()}"
            )

        return "\n\n".join(extracted_pages)

    except Exception as error:
        raise ValueError(
            f"PDF OCR failed: {str(error)}"
        ) from error

    finally:
        if document is not None:
            document.close()


# ==========================================
# 4. MAIN DOCUMENT EXTRACTION FUNCTION
# ==========================================

def extract_document_text(
    file_bytes: bytes,
    filename: str
) -> str:
    """
    Identify document type and extract its text.
    """

    extension = Path(filename).suffix.lower()

    if not file_bytes:
        raise ValueError("Uploaded document is empty")

    if extension == ".pdf":

        return extract_text_from_pdf(file_bytes)

    elif extension in [".png", ".jpg", ".jpeg"]:

        return extract_text_from_image(file_bytes)

    else:

        raise ValueError(
            "Unsupported document format. "
            "Only PDF, PNG, JPG and JPEG are supported."
        )


# ==========================================
# 5. OCR HEALTH CHECK
# ==========================================

def check_ocr_engine() -> dict:
    """
    Check whether Tesseract OCR is available.
    """

    try:
        version = str(
            pytesseract.get_tesseract_version()
        )

        return {
            "status": "available",
            "version": version
        }

    except Exception as error:

        return {
            "status": "unavailable",
            "error": str(error)
        }
