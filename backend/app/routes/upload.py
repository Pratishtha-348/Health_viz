# backend/app/routes/upload.py
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.models.schemas import UploadResponse, HealthMetrics
from app.utils.helpers import parse_pdf, parse_image, extract_metrics_from_text
from app.utils.storage import save_report

router = APIRouter()

@router.post("/upload_report", response_model=UploadResponse)
async def upload_report(file: UploadFile = File(...)):
    filename = file.filename or "report"
    file_bytes = await file.read()

    if filename.lower().endswith(".pdf"):
        text = parse_pdf(file_bytes)
    elif filename.lower().endswith((".jpg", ".jpeg", ".png")):
        text = parse_image(file_bytes)
    elif filename.lower().endswith(".txt"):
        try:
            text = file_bytes.decode("utf-8", errors="ignore")
        except Exception:
            text = ""
    else:
        raise HTTPException(status_code=400, detail="Unsupported file type")

    if not text.strip():
        raise HTTPException(status_code=400, detail="No text extracted from file")

    metrics_obj = extract_metrics_from_text(text)
    metrics = metrics_obj.dict()

    # save ephemeral report
    report_id = save_report(filename, text, metrics)

    response = {
        "filename": filename,
        "metrics": metrics,
        "message": "Report processed successfully",
        # include id so frontend can call /analysis/:id
        "report_id": report_id
    }
    # UploadResponse currently expects filename/metrics/message. Pydantic model still compatible.
    return response
