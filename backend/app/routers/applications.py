
import json
import os
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Application, Document, AuditLog, Admin
from ..schemas import ApplicationCreate, ApplicationOut, ReviewRequest
from ..services.risk_engine import calculate_risk
from ..services.ocr_service import extract_document_text
from ..services.document_parser import parse_business_document
from ..services.verification_service import compare_business_details
from ..security import get_current_admin


router = APIRouter(prefix="/applications", tags=["Applications"])

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "uploads"))
MAX_FILE_SIZE = 5 * 1024 * 1024
ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg"}


@router.post(
    "",
    response_model=ApplicationOut,
    status_code=status.HTTP_201_CREATED,
)
def create_application(
    payload: ApplicationCreate,
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    """Create a new KYC/KYB application as an authenticated administrator."""
    data = payload.model_dump()
    score, level, reasons = calculate_risk(data)

    application = Application(
        **data,
        risk_score=score,
        risk_level=level,
        risk_reasons="; ".join(reasons),
    )

    db.add(application)
    db.flush()

    db.add(
        AuditLog(
            application_id=application.id,
            action="submitted",
            details="Application submitted",
        )
    )

    db.commit()
    db.refresh(application)
    return application


@router.get("", response_model=list[ApplicationOut])
def list_applications(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    """Return applications, newest first. Requires admin authentication."""
    if skip < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="skip cannot be negative",
        )

    if limit < 1 or limit > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="limit must be between 1 and 100",
        )

    return (
        db.query(Application)
        .order_by(Application.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


@router.get("/{application_id}", response_model=ApplicationOut)
def get_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    """Return one application and its related documents."""
    application = (
        db.query(Application)
        .filter(Application.id == application_id)
        .first()
    )

    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )

    return application


@router.post(
    "/{application_id}/documents",
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(
    application_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    """
    Save a document, run OCR, parse the extracted business details,
    compare those details with the application, and return the result.
    """
    application = (
        db.query(Application)
        .filter(Application.id == application_id)
        .first()
    )

    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )

    original_filename = Path(file.filename or "uploaded_document").name
    suffix = Path(original_filename).suffix.lower()

    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF, PNG and JPG files are allowed",
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty",
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Maximum file size is 5 MB",
        )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    stored_filename = f"{uuid.uuid4().hex}{suffix}"
    file_path = UPLOAD_DIR / stored_filename

    try:
        file_path.write_bytes(content)

        # Step 1: Extract text using OCR.
        extracted_text = extract_document_text(content, original_filename)

        # Step 2: Parse extracted text into business details.
        extracted_data = parse_business_document(extracted_text)

        # Step 3: Compare document details with the application.
        application_data = {
            column.name: getattr(application, column.name)
            for column in application.__table__.columns
        }
        verification_result = compare_business_details(
            application_data,
            extracted_data,
        )

        # Step 4: Save document metadata.
        document = Document(
            application_id=application_id,
            original_filename=original_filename,
            stored_filename=stored_filename,
            content_type=file.content_type,
            file_size=len(content),
            verification_result=json.dumps(verification_result, default=str),
        )

        db.add(document)
        db.flush()

        # Step 5: Save verification results in the audit trail.
        db.add(
            AuditLog(
                application_id=application_id,
                action="document_uploaded_and_verified",
                details=json.dumps(
                    verification_result,
                    default=str,
                ),
            )
        )

        db.commit()
        db.refresh(document)

        return {
            "document": {
                "id": document.id,
                "filename": document.original_filename,
                "size": document.file_size,
            },
            "verification": verification_result,
        }

    except HTTPException:
        db.rollback()

        if file_path.exists():
            file_path.unlink()

        raise

    except Exception as exc:
        db.rollback()

        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Document processing failed: {str(exc)}",
        ) from exc

    finally:
        await file.close()


@router.get("/{application_id}/documents/{document_id}/file")
def download_application_document(
    application_id: int,
    document_id: int,
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    """Serve an application document to an authenticated administrator."""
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
    "/{application_id}/review",
    response_model=ApplicationOut,
)
def review_application(
    application_id: int,
    payload: ReviewRequest,
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    """Allow an authenticated administrator to review an application."""
    application = (
        db.query(Application)
        .filter(Application.id == application_id)
        .first()
    )

    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )

    application.status = payload.decision
    application.reviewer_note = payload.reviewer_note

    db.add(
        AuditLog(
            application_id=application_id,
            action="reviewed",
            details=(
                f"Reviewed by {current_admin.email}: "
                f"{payload.decision}: {payload.reviewer_note}"
            ),
        )
    )

    db.commit()
    db.refresh(application)

    return application


@router.get("/{application_id}/audit")
def get_audit_log(
    application_id: int,
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    """Return audit events. Requires admin authentication."""
    application = (
        db.query(Application)
        .filter(Application.id == application_id)
        .first()
    )

    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )

    return [
        {
            "id": item.id,
            "action": item.action,
            "details": item.details,
            "created_at": item.created_at,
        }
        for item in application.audit_logs
    ]
