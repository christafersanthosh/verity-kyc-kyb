
import json
import os
import uuid
import traceback
from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
)
from sqlalchemy.orm import Session
from fastapi.responses import FileResponse

from ..database import get_db
from ..models import Application, Document, AuditLog
from ..schemas import ApplicationCreate, ApplicationOut
from ..services.risk_engine import calculate_risk
from ..services.ocr_service import extract_document_text
from ..services.document_parser import parse_business_document
from ..services.verification_service import compare_business_details
from ..security import get_current_principal


router = APIRouter(
    prefix="/applicant",
    tags=["Applicant Portal"]
)

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "uploads"))
MAX_FILE_SIZE = 5 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".png",
    ".jpg",
    ".jpeg"
}


# Check whether the logged-in user is an applicant
def applicant_account(principal):
    if principal["role"] != "applicant":
        raise HTTPException(
            status_code=403,
            detail="Applicant access required"
        )

    return principal["account"]


# Submit a new KYC/KYB application
@router.post(
    "/applications",
    response_model=ApplicationOut,
    status_code=201
)
def submit_application(
    payload: ApplicationCreate,
    db: Session = Depends(get_db),
    principal=Depends(get_current_principal)
):
    user = applicant_account(principal)

    data = payload.model_dump()
    data["email"] = user.email

    score, level, reasons = calculate_risk(data)

    app = Application(
        **data,
        applicant_id=user.id,
        risk_score=score,
        risk_level=level,
        risk_reasons="; ".join(reasons)
    )

    db.add(app)
    db.flush()

    db.add(
        AuditLog(
            application_id=app.id,
            action="submitted",
            details=f"Submitted by applicant {user.email}"
        )
    )

    db.commit()
    db.refresh(app)

    return app


# Get all applications belonging to the logged-in applicant
@router.get(
    "/applications",
    response_model=list[ApplicationOut]
)
def my_applications(
    db: Session = Depends(get_db),
    principal=Depends(get_current_principal)
):
    user = applicant_account(principal)

    applications = (
        db.query(Application)
        .filter(Application.applicant_id == user.id)
        .order_by(Application.created_at.desc())
        .all()
    )

    return applications


# Get one application belonging to the logged-in applicant
@router.get(
    "/applications/{application_id}",
    response_model=ApplicationOut
)
def my_application(
    application_id: int,
    db: Session = Depends(get_db),
    principal=Depends(get_current_principal)
):
    user = applicant_account(principal)

    app = (
        db.query(Application)
        .filter(
            Application.id == application_id,
            Application.applicant_id == user.id
        )
        .first()
    )

    if not app:
        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    return app


# Upload and verify an applicant's document
@router.get("/applications/{application_id}/documents/{document_id}/file")
def download_my_document(
    application_id: int,
    document_id: int,
    db: Session = Depends(get_db),
    principal=Depends(get_current_principal),
):
    """Serve a document only to the applicant who owns its application."""
    user = applicant_account(principal)
    application = (
        db.query(Application)
        .filter(Application.id == application_id, Application.applicant_id == user.id)
        .first()
    )
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    document = (
        db.query(Document)
        .filter(Document.id == document_id, Document.application_id == application_id)
        .first()
    )
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    file_path = (UPLOAD_DIR / document.stored_filename).resolve()
    upload_root = UPLOAD_DIR.resolve()
    if upload_root not in file_path.parents or not file_path.is_file():
        raise HTTPException(status_code=404, detail="Stored document is unavailable")
    media_type = document.content_type or "application/octet-stream"
    if media_type not in {"application/pdf", "image/png", "image/jpeg"}:
        media_type = "application/octet-stream"
    return FileResponse(
        path=file_path,
        media_type=media_type,
        filename=document.original_filename,
        content_disposition_type="inline",
    )


@router.post(
    "/applications/{application_id}/documents",
    status_code=201
)
async def upload_my_document(
    application_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    principal=Depends(get_current_principal)
):
    user = applicant_account(principal)

    # Confirm that the application belongs to this applicant
    app = (
        db.query(Application)
        .filter(
            Application.id == application_id,
            Application.applicant_id == user.id
        )
        .first()
    )

    if not app:
        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    # Validate uploaded filename and extension
    filename = Path(file.filename or "document").name
    suffix = Path(filename).suffix.lower()

    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, PNG and JPG files are allowed"
        )

    # Read uploaded file as bytes
    content = await file.read(MAX_FILE_SIZE + 1)

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Maximum file size is 5 MB"
        )

    # Create upload directory
    UPLOAD_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # Generate a unique stored filename
    stored = uuid.uuid4().hex + suffix
    path = UPLOAD_DIR / stored

    try:
        # Save uploaded document
        path.write_bytes(content)

        # Extract text from PDF or image
        # Pass bytes and original filename
        text = extract_document_text(content, filename)

        # Extract business details from document text
        extracted = parse_business_document(text)

        # Convert SQLAlchemy Application object into dictionary
        application_data = {
            column.name: getattr(app, column.name)
            for column in app.__table__.columns
        }

        # Compare application information with extracted details
        result = compare_business_details(
            application_data,
            extracted
        )

        # Save document information in database
        doc = Document(
            application_id=app.id,
            original_filename=filename,
            stored_filename=stored,
            content_type=file.content_type,
            file_size=len(content),
            verification_result=json.dumps(result, default=str)
        )

        db.add(doc)
        db.flush()

        # Add audit record
        db.add(
            AuditLog(
                application_id=app.id,
                action="document_uploaded_and_verified",
                details=json.dumps(result, default=str)
            )
        )

        db.commit()
        db.refresh(doc)

        return {
            "document": {
                "id": doc.id,
                "filename": doc.original_filename,
                "size": doc.file_size
            },
            "verification": result
        }

    except HTTPException:
        db.rollback()

        if path.exists():
            path.unlink()

        raise

    except Exception as exc:
        db.rollback()

        print("\n========== DOCUMENT UPLOAD ERROR ==========")
        traceback.print_exc()
        print("============================================\n")

        if path.exists():
            path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Document processing failed. Check backend terminal for details."
        ) from exc

    finally:
        await file.close()
