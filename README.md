# Verity KYC/KYB Verification Platform

This package contains the updated FastAPI backend and React/Vite frontend.

## Features included in this update

- Applicant registration/login and applicant-owned application listing.
- Secure applicant document upload with 5 MB limit and extension allowlist.
- OCR extraction for PDF, PNG and JPG using Tesseract.
- Parsed field comparison and verification-result persistence on each document.
- Admin-only document view/download endpoint.
- Applicant document access restricted to the owner of the application.
- Admin application review: approve, reject, or request information with reviewer notes.
- Applicant portal displays current status and reviewer notes.
- Additive SQLite migration for the new document verification-result column.
- Configurable Tesseract executable path.
- Git ignore rules and safe `.env.example` templates.

## Local setup

### Backend (Windows CMD)

```cmd
cd backend
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
copy .env.example .env
```

Edit `backend\.env` and set a unique `JWT_SECRET_KEY`. Install Tesseract OCR separately. If Tesseract is not on PATH, set `TESSERACT_CMD` in `.env`.

Start the API:

```cmd
python -m uvicorn app.main:app --reload
```

API docs: http://127.0.0.1:8000/docs

### Frontend (second CMD window)

```cmd
cd frontend
npm install
copy .env.example .env
npm run dev
```

Open the Vite URL printed in the terminal (normally http://localhost:5173).

## Tests and verification status

The Python source files passed syntax compilation. The risk-engine and verification-service focused tests passed (6 tests). The complete backend test suite could not be validated in this build environment because it lacks the local Windows Tesseract executable and the `pwdlib` dependency. The frontend production build could not be run here because frontend dependencies were not installed successfully. Run `python -m pytest -v` and `npm run build` on your Windows development machine after installing dependencies.

## Important production/security notes

- Never commit `.env`, real secrets, local databases, or applicant documents.
- Uploaded files are served through authenticated API routes, not a public static uploads directory.
- Automated OCR comparison is not a legal identity or business-registry validation. Reviewers must independently verify source documents and make final decisions.
- For production, use HTTPS, a strong unique JWT secret, a managed persistent database, private object storage, backups, rate limiting, malware scanning, and a documented retention/deletion policy.
- Review the generated `.env.example` files and set deployment-specific CORS origins before production.
