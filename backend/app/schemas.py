from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field

class ApplicationCreate(BaseModel):
    application_type: Literal["individual", "business"]
    applicant_name: str = Field(min_length=2, max_length=160)
    email: EmailStr
    country: str = Field(min_length=2, max_length=80)
    registration_number: Optional[str] = Field(default=None, max_length=100)
    description: Optional[str] = Field(default=None, max_length=2000)

class ReviewRequest(BaseModel):
    decision: Literal["approved", "rejected", "needs_information"]
    reviewer_note: str = Field(min_length=3, max_length=1000)

class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    original_filename: str
    content_type: Optional[str]
    file_size: int
    created_at: datetime

class ApplicationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    application_type: str
    applicant_name: str
    email: str
    country: str
    registration_number: Optional[str]
    description: Optional[str]
    status: str
    risk_score: int
    risk_level: str
    risk_reasons: str
    reviewer_note: Optional[str]
    created_at: datetime
    updated_at: datetime
    documents: list[DocumentOut] = []
