
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    Text,
    Boolean
)
from sqlalchemy.orm import relationship

from .database import Base


def utcnow():
    return datetime.now(timezone.utc)


# --------------------------------------------------
# 1. APPLICATION MODEL
# --------------------------------------------------

class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    application_type = Column(String(20), nullable=False)
    applicant_name = Column(String(160), nullable=False)
    email = Column(String(254), nullable=False, index=True)
    country = Column(String(80), nullable=False)
    registration_number = Column(String(100), nullable=True)
    applicant_id = Column(Integer, ForeignKey("applicants.id"), nullable=True, index=True)
    applicant = relationship("Applicant", back_populates="applications")
    description = Column(Text, nullable=True)

    status = Column(String(30), nullable=False, default="submitted")

    risk_score = Column(Integer, nullable=False, default=0)
    risk_level = Column(String(20), nullable=False, default="low")
    risk_reasons = Column(Text, nullable=False, default="")

    reviewer_note = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        default=utcnow,
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        default=utcnow,
        onupdate=utcnow,
        nullable=False
    )

    documents = relationship(
        "Document",
        back_populates="application",
        cascade="all, delete-orphan"
    )

    audit_logs = relationship(
        "AuditLog",
        back_populates="application",
        cascade="all, delete-orphan"
    )


# --------------------------------------------------
# 2. DOCUMENT MODEL
# --------------------------------------------------

class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)

    application_id = Column(
        Integer,
        ForeignKey("applications.id"),
        nullable=False
    )

    original_filename = Column(String(255), nullable=False)
    stored_filename = Column(String(255), nullable=False)
    content_type = Column(String(100), nullable=True)
    file_size = Column(Integer, nullable=False)
    verification_result = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        default=utcnow,
        nullable=False
    )

    application = relationship(
        "Application",
        back_populates="documents"
    )


# --------------------------------------------------
# 3. AUDIT LOG MODEL
# --------------------------------------------------

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)

    application_id = Column(
        Integer,
        ForeignKey("applications.id"),
        nullable=False
    )

    action = Column(String(80), nullable=False)
    details = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        default=utcnow,
        nullable=False
    )

    application = relationship(
        "Application",
        back_populates="audit_logs"
    )


# --------------------------------------------------
# 4. ADMIN MODEL
# --------------------------------------------------

class Admin(Base):
    __tablename__ = "admins"

    id = Column(Integer, primary_key=True, index=True)

    email = Column(
        String(254),
        unique=True,
        index=True,
        nullable=False
    )

    hashed_password = Column(
        String(255),
        nullable=False
    )

    role = Column(
        String(30),
        nullable=False,
        default="admin"
    )

    is_active = Column(
        Boolean,
        nullable=False,
        default=True
    )

    created_at = Column(
        DateTime(timezone=True),
        default=utcnow,
        nullable=False
    )



class Applicant(Base):
    __tablename__ = "applicants"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(160), nullable=False)
    email = Column(String(254), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    applications = relationship("Application", back_populates="applicant")
