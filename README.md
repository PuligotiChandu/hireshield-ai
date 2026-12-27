# HireShield AI — Recruitment Scam Risk Screening

An explainable recruitment-message screening MVP informed by:
- National Career Service (NCS) jobseeker fraud-awareness campaign.
- CERT-In Advisory CIAD-2026-0020 (AI-driven phishing, impersonation, urgency, fake websites and sensitive-data risks).

This is a screening aid, not proof that a person or company is fraudulent. It does not verify employers or reliably identify AI-generated text.

## Features
- Paste a job post, recruiter message or offer text.
- Rule-based indicators with highlighted evidence.
- Risk band and practical safety recommendations.
- Synthetic labelled dataset and optional TF-IDF + Logistic Regression training.
- Evaluation metrics (precision, recall, F1, confusion matrix).
- React + Vite frontend and FastAPI backend.

## Run locally

### Backend (Windows PowerShell)
```powershell
cd backend
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```
API: http://127.0.0.1:8000
Docs: http://127.0.0.1:8000/docs

### Frontend (new terminal)
```powershell
cd frontend
npm install
npm run dev
```
Open the Vite URL shown in terminal (normally http://localhost:5173).

## Optional ML model
After installing backend requirements:
```powershell
cd backend
python train.py
```
The training script uses only the clearly-labelled synthetic CSV in `data/synthetic_jobs.csv`. It reports held-out metrics and saves `app/model.joblib`. The API uses the model only if that file exists; otherwise it runs rules-only.

## API
- `GET /api/v1/health`
- `POST /api/v1/analyze` with `{"text":"..."}`
- `POST /api/v1/analyze-file` with multipart field `file` (`.pdf` or a supported image)
- `POST /api/v1/export/pdf` with `{"filename":"...pdf","result":{...}}`
- `GET /api/v1/metrics`

## PDF and image analysis
The analyzer accepts PDF, PNG, JPG, JPEG, WEBP, BMP and TIFF uploads up to 10 MB.
PDF text layers are extracted directly. Scanned or image-only PDF pages and standalone
images are processed with Tesseract OCR when the Tesseract executable is installed.
OCR availability is the only server-side external requirement added for image analysis.
Analysis results can be downloaded as a PDF report from the frontend.
The frontend can also download a PNG summary of the analysis results.

## Deploy as a public website
This repository includes a Dockerfile and Render Blueprint for hosting the frontend
and API together under one public URL. Create a Blueprint in Render from this GitHub
repository and deploy the `hireshield-ai` service. The container includes Tesseract
OCR for scanned PDFs and images. The frontend keeps using the local API automatically
in development and uses the same-origin API when deployed.

On Render's free service tier, the service may spin down while idle and take a little
time to respond to the first request after inactivity. Uploaded content is processed
in memory and is not saved by this demo.

## Responsible use
- Scores are heuristic prioritisation scores, not calibrated fraud probabilities.
- Rules may produce false positives and false negatives.
- A personal email address, missing website, unusual wording or AI-like language alone does not prove fraud.
- Do not submit OTPs, passwords, full bank/card details or other sensitive personal information.
- Verify an employer using contact details found independently on its official website.
- The sample dataset is synthetic and cannot support real-world accuracy claims.
