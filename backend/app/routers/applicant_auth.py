from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Applicant
from ..security import hash_password, verify_password, create_access_token, get_current_principal

router = APIRouter(prefix="/applicant-auth", tags=["Applicant Authentication"])

class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=160)
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    email = str(payload.email).lower()
    if db.query(Applicant).filter(Applicant.email == email).first():
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    account = Applicant(full_name=payload.full_name.strip(), email=email, hashed_password=hash_password(payload.password))
    db.add(account); db.commit(); db.refresh(account)
    token = create_access_token({"sub": str(account.id), "email": account.email, "role": "applicant"})
    return {"access_token": token, "token_type": "bearer", "user": {"id": account.id, "full_name": account.full_name, "email": account.email, "role": "applicant"}}

@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    account = db.query(Applicant).filter(Applicant.email == str(payload.email).lower()).first()
    if not account or not account.is_active or not verify_password(payload.password, account.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_access_token({"sub": str(account.id), "email": account.email, "role": "applicant"})
    return {"access_token": token, "token_type": "bearer", "user": {"id": account.id, "full_name": account.full_name, "email": account.email, "role": "applicant"}}

@router.get("/me")
def me(principal=Depends(get_current_principal)):
    if principal["role"] != "applicant":
        raise HTTPException(status_code=403, detail="Applicant access required")
    user = principal["account"]
    return {"id": user.id, "full_name": user.full_name, "email": user.email, "role": "applicant"}
