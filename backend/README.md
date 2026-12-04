# Verity KYC/KYB Backend

FastAPI backend for applicant onboarding, document OCR, verification, risk scoring, administrator review, and audit history.

## Local setup (Windows CMD)

```cmd
cd backend
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` and set a unique `JWT_SECRET_KEY`. Install Tesseract OCR separately and set `TESSERACT_CMD` in `.env` if it is not available on PATH.

Run:

```cmd
python -m uvicorn app.main:app --reload
```

API docs: http://127.0.0.1:8000/docs

## Security notes

- Never commit `.env`, database files, uploaded applicant documents, virtual environments, or secrets.
- Uploaded documents are stored under `UPLOAD_DIR` and are served only through authenticated admin or owner-checked applicant endpoints.
- The local SQLite migration adds the document verification-result column without deleting existing rows.
- Use a persistent database and private object storage for production deployment.
- Automated OCR matching is decision support; an authorized reviewer must make final KYC/KYB decisions.
