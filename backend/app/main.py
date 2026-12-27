from pathlib import Path
from io import BytesIO

import fitz
import pytesseract
from PIL import Image
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from .rules import analyze_rules

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model.joblib"

app = FastAPI(
    title="HireShield AI API",
    description="Explainable recruitment risk screening MVP. Results are indicators, not proof of fraud.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AnalyzeRequest(BaseModel):
    text: str = Field(min_length=10, max_length=12000)


def run_analysis(text: str):
    result = analyze_rules(text)
    result["model_status"] = "rules_only"
    result["model_note"] = "This MVP uses explainable rules. Train the optional synthetic-data classifier with train.py; its output is supplementary and not a real-world fraud probability."
    if MODEL_PATH.exists():
        try:
            import joblib
            model = joblib.load(MODEL_PATH)
            probability = float(model.predict_proba([text])[0][1])
            result["ml_score"] = round(probability * 100, 1)
            result["model_status"] = "rules_plus_synthetic_ml"
        except Exception:
            result["model_note"] = "Saved model could not be loaded; rules-only result returned."
    return result


def ocr_image(image):
    try:
        return pytesseract.image_to_string(image).strip()
    except pytesseract.TesseractNotFoundError:
        raise HTTPException(
            status_code=503,
            detail="OCR is unavailable because Tesseract OCR is not installed on the server.",
        )


def extract_file_text(filename: str, content: bytes):
    lower_name = filename.lower()
    if lower_name.endswith(".pdf"):
        try:
            document = fitz.open(stream=content, filetype="pdf")
        except Exception:
            raise HTTPException(status_code=422, detail="The uploaded PDF could not be opened.")

        extracted_parts = []
        ocr_parts = []
        for page in document:
            page_text = page.get_text("text").strip()
            if page_text:
                extracted_parts.append(page_text)
            if len(page_text) < 40:
                pixmap = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                image = Image.open(BytesIO(pixmap.tobytes("png")))
                ocr_text = ocr_image(image)
                if ocr_text:
                    ocr_parts.append(ocr_text)
        document.close()
        text = "\n".join(extracted_parts + ocr_parts).strip()
        source_type = "PDF"
    elif lower_name.endswith((".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff")):
        try:
            image = Image.open(BytesIO(content)).convert("RGB")
        except Exception:
            raise HTTPException(status_code=422, detail="The uploaded image could not be opened.")
        text = ocr_image(image)
        source_type = "Image"
    else:
        raise HTTPException(status_code=422, detail="Only PDF and image files (.pdf, .png, .jpg, .jpeg, .webp, .bmp, .tiff) are supported.")

    if len(text) < 10:
        raise HTTPException(status_code=422, detail="No readable text was found in the uploaded file.")
    if len(text) > 12000:
        text = text[:12000]
    return text, source_type

@app.get("/api/v1/health")
def health():
    return {"status": "ok", "service": "HireShield AI", "ml_model_available": MODEL_PATH.exists()}

@app.post("/api/v1/analyze")
def analyze(payload: AnalyzeRequest):
    text = payload.text.strip()
    if len(text) < 10:
        raise HTTPException(status_code=422, detail="Please provide a longer job or recruiter message.")
    return run_analysis(text)


@app.post("/api/v1/analyze-file")
async def analyze_file(file: UploadFile = File(...)):
    content = await file.read()
    if not content:
        raise HTTPException(status_code=422, detail="The uploaded file is empty.")
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="The uploaded file exceeds the 10 MB limit.")
    text, source_type = extract_file_text(file.filename or "upload", content)
    result = run_analysis(text)
    result["source"] = {
        "type": source_type,
        "filename": file.filename,
        "extracted_characters": len(text),
    }
    result["extracted_text"] = text
    return result


class ExportRequest(BaseModel):
    filename: str = Field(default="hireshield-analysis.pdf", max_length=120)
    result: dict


@app.post("/api/v1/export/pdf")
def export_pdf(payload: ExportRequest):
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    y = height - 50

    pdf.setTitle("HireShield AI Analysis")
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, y, "HireShield AI Analysis")
    y -= 32
    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, y, f"Risk score: {payload.result.get('risk_score', 0)} / 100")
    y -= 18
    pdf.drawString(50, y, f"Risk level: {str(payload.result.get('risk_level', 'unknown')).upper()}")
    y -= 18
    pdf.drawString(50, y, f"Verdict: {payload.result.get('verdict', '')}")
    y -= 30

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Detected signals")
    y -= 18
    pdf.setFont("Helvetica", 10)
    signals = payload.result.get("signals", [])
    if not signals:
        pdf.drawString(50, y, "No configured rule matched this message.")
        y -= 18
    for signal in signals:
        for line in (f"{signal.get('name')} [{signal.get('severity')}] - {signal.get('explanation')}",):
            for chunk in [line[i:i + 105] for i in range(0, len(line), 105)]:
                if y < 70:
                    pdf.showPage()
                    y = height - 50
                    pdf.setFont("Helvetica", 10)
                pdf.drawString(50, y, chunk)
                y -= 14

    y -= 12
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Recommended actions")
    y -= 18
    pdf.setFont("Helvetica", 10)
    for recommendation in payload.result.get("recommendations", []):
        for chunk in [recommendation[i:i + 105] for i in range(0, len(recommendation), 105)]:
            if y < 70:
                pdf.showPage()
                y = height - 50
                pdf.setFont("Helvetica", 10)
            pdf.drawString(50, y, chunk)
            y -= 14

    y -= 12
    if y < 95:
        pdf.showPage()
        y = height - 50
    pdf.setFont("Helvetica-Bold", 9)
    pdf.drawString(50, y, "Disclaimer")
    y -= 14
    pdf.setFont("Helvetica", 8)
    disclaimer = payload.result.get("disclaimer", "")
    pdf.drawString(50, y, disclaimer[:150])

    pdf.save()
    buffer.seek(0)
    filename = payload.filename if payload.filename.lower().endswith(".pdf") else f"{payload.filename}.pdf"
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )

@app.get("/api/v1/metrics")
def metrics():
    metrics_path = BASE_DIR / "metrics.json"
    if metrics_path.exists():
        import json
        return json.loads(metrics_path.read_text(encoding="utf-8"))
    return {
        "status": "not_trained",
        "message": "Run `python train.py` to evaluate the synthetic classifier on a held-out split.",
        "dataset": "backend/data/synthetic_jobs.csv",
        "warning": "Synthetic-data metrics are educational and do not represent real-world performance."
    }


FRONTEND_DIST = BASE_DIR.parent.parent / "frontend" / "dist"
if FRONTEND_DIST.is_dir():
    app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="frontend")
