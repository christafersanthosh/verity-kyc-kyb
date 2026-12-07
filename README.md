# Verity KYC/KYB Verification Platform

Verity is a full-stack KYC (Know Your Customer) and KYB (Know Your Business) verification platform built with a FastAPI backend and React/Vite frontend.

The platform streamlines applicant onboarding, document processing, OCR-based information extraction, verification, risk assessment, and administrative review.

## Features

- Applicant registration/login and applicant-owned application listing.
- Secure applicant document upload with 5 MB limit and extension allowlist.
- OCR extraction for PDF, PNG and JPG using Tesseract.
- Parsed field comparison and verification-result persistence on each document.
- Admin-only document view/download endpoint.
- Applicant document access restricted to the owner of the application.
- Admin application review: approve, reject, or request information with reviewer notes.
- Applicant portal displays current status and reviewer notes.
- Explainable risk scoring and risk classification.
- Audit logging of application review activities.
- Additive SQLite migration for the new document verification-result column.
- Configurable Tesseract executable path.

## Technology Stack

- **Frontend:** React, Vite, Tailwind CSS
- **Backend:** Python, FastAPI
- **Database:** SQLite, SQLAlchemy
- **Authentication:** JWT
- **OCR:** Tesseract OCR
- **PDF Processing:** pdfplumber
- **Validation:** Pydantic
- **Testing:** pytest


## System Architecture

Verity follows a full-stack architecture consisting of a React frontend, FastAPI backend, document processing services, risk assessment engine and relational database.

### Architecture Diagram

```mermaid
flowchart TD
    A[Applicant Portal] --> C[React + Vite Frontend]
    B[Admin Dashboard] --> C

    C -->|REST API / HTTP| D[FastAPI Backend]

    D --> E[JWT Authentication]
    D --> F[Application Management]
    D --> G[Document Management]

    G --> H[OCR Processing]
    H --> I[Tesseract OCR]
    H --> J[PDF Text Extraction]

    I --> K[Information Extraction]
    J --> K

    K --> L[Document Verification]
    L --> M[Risk Assessment Engine]

    D --> N[(SQLite Database)]
    F --> N
    G --> N
    L --> N
    M --> N

    D --> O[Audit Logging]
    O --> N
```

### Architecture Components

- **Frontend:** React and Vite provide separate applicant and administrator interfaces.
- **Backend:** FastAPI handles REST API requests and application business logic.
- **Authentication:** JWT-based authentication protects application endpoints.
- **OCR Engine:** Tesseract OCR and PDF processing extract information from submitted documents.
- **Verification Engine:** Compares extracted document information with applicant-submitted details.
- **Risk Assessment:** Calculates risk scores and classifies applications based on defined risk factors.
- **Database:** SQLite with SQLAlchemy stores application records, document information and audit logs.
- **API Documentation:** Swagger UI provides interactive API testing and documentation.

## Project Structure

```text
verity-kyc-kyb/
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   ├── services/
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   └── security.py
│   ├── tests/
│   ├── requirements.txt
│   └── create_admin.py
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
├── .gitignore
└── README.md
```

## Application Screenshots

### Frontend – Administrator Dashboard

![Admin Dashboard](docs/screenshots/admin-dashboard.png)

### Application Management

![Applications](docs/screenshots/applications.png)

### Application Details and Risk Assessment

![Application Details](docs/screenshots/application-details.png)

### Applicant Portal

![Applicant Portal](docs/screenshots/applicant-portal.png)

### Login Interface

![Login](docs/screenshots/login.png)

## Backend – API Documentation

Built using FastAPI with interactive Swagger UI documentation.

### Swagger API Overview

![Swagger Overview](docs/screenshots/swagger-overview.png)

### Document Upload API

![Document Upload API](docs/screenshots/document-upload-api.png)

### API Response

![API Response](docs/screenshots/api-response.png)

## Local Setup

### Backend (Windows CMD)

```cmd
cd backend
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
copy .env.example .env
```

Edit `backend\.env` and set a unique `JWT_SECRET_KEY`. Install Tesseract OCR separately. If Tesseract is not on PATH, configure `TESSERACT_CMD` in `.env`.

Start the API:

```cmd
python -m uvicorn app.main:app --reload
```

Backend URL: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

### Frontend (second CMD window)

```cmd
cd frontend
npm install
copy .env.example .env
npm run dev
```

Open the Vite URL printed in the terminal (normally http://localhost:5173).

## Testing and Verification

The project was tested in the local Windows development environment.

- Backend test suite: 11 tests passed, 1 warning.
- Frontend production build: Successful.
- Backend health endpoint: Verified.
- API documentation: Verified.
- Applicant registration and login: Tested.
- Application submission and document upload: Tested.
- Admin review and application status updates: Tested.
- Audit log retrieval: Tested.

Run backend tests:

```cmd
python -m pytest -v
```

Run frontend production build:

```cmd
npm run build
```

## Application Workflow

1. Applicant registers and logs in.
2. Applicant submits a KYC/KYB application.
3. Applicant uploads supporting documents.
4. OCR extracts information from uploaded documents.
5. Verification services compare extracted information with submitted information.
6. The risk engine calculates a risk score and classification.
7. Administrator reviews the application.
8. Administrator approves, rejects, or requests additional information.
9. Review activities are recorded in the audit log.

## Important Production and Security Notes

- Never commit `.env`, real secrets, local databases, or applicant documents.
- Uploaded files are served through authenticated API routes, not a public static uploads directory.
- Automated OCR comparison is not a legal identity or business-registry validation. Reviewers must independently verify source documents and make final decisions.
- For production, use HTTPS, a strong unique JWT secret, a managed persistent database, private object storage, backups, rate limiting, malware scanning, and a documented retention/deletion policy.
- Review the generated `.env.example` files and set deployment-specific CORS origins before production.

## Project Status

**Working portfolio MVP – Local development and testing completed.**

Production deployment and external verification-service integrations are future enhancements.

## Author

**Christafer Santhosh**

GitHub: https://github.com/christafersanthosh

Repository: https://github.com/christafersanthosh/verity-kyc-kyb
