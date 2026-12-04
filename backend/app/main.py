from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine
from .routers.applications import router as applications_router
from .routers.auth import router as auth_router
from .routers.applicant_auth import router as applicant_auth_router
from .routers.applicant import router as applicant_router

# Create tables and apply additive SQLite migrations for existing local databases.
Base.metadata.create_all(bind=engine)
if engine.dialect.name == "sqlite":
    from sqlalchemy import inspect, text

    inspector = inspect(engine)
    table_names = set(inspector.get_table_names())

    if "applications" in table_names:
        app_columns = {column["name"] for column in inspector.get_columns("applications")}
        if "applicant_id" not in app_columns:
            with engine.begin() as connection:
                connection.execute(
                    text("ALTER TABLE applications ADD COLUMN applicant_id INTEGER REFERENCES applicants(id)")
                )

    if "documents" in table_names:
        document_columns = {column["name"] for column in inspector.get_columns("documents")}
        if "verification_result" not in document_columns:
            with engine.begin() as connection:
                connection.execute(
                    text("ALTER TABLE documents ADD COLUMN verification_result TEXT")
                )

app = FastAPI(
    title="KYB/KYC Verification Platform",
    description="KYB/KYC Verification Platform API",
    version="1.0.0",
)

# Allow requests from the React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
app.include_router(applications_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(applicant_auth_router, prefix="/api/v1")
app.include_router(applicant_router, prefix="/api/v1")


@app.get("/", tags=["Health"])
def root():
    return {
        "message": "KYB/KYC Verification Platform API",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}
