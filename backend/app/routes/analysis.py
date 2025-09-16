# backend/app/routes/analysis.py
from fastapi import APIRouter, HTTPException
from app.utils.storage import get_report
from app.services.analyzer import analyze

router = APIRouter()

@router.get("/analysis/{report_id}")
def get_analysis(report_id: str):
    report = get_report(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found or expired")
    metrics = report["metrics"]
    analysis = analyze(metrics)
    # include raw values and analysis for frontend visuals
    return {
        "report_id": report_id,
        "filename": report["filename"],
        "metrics": metrics,
        "analysis": analysis
    }
