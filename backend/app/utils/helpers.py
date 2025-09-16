import re
import fitz
import pytesseract
from PIL import Image
from pdf2image import convert_from_bytes
import io
from app.models.schemas import HealthMetrics

def extract_metrics_from_text(text: str) -> HealthMetrics:
    hr = re.search(r"Heart\s*Rate[:\-]?\s*(\d+)", text, re.I)
    bp = re.search(r"Blood\s*Pressure[:\-]?\s*(\d+/\d+)", text, re.I)
    chol = re.search(r"Cholesterol[:\-]?\s*(\d+)", text, re.I)
    glu = re.search(r"Glucose[:\-]?\s*(\d+)", text, re.I)
    bmi = re.search(r"BMI[:\-]?\s*([\d.]+)", text, re.I)

    return HealthMetrics(
        heart_rate=int(hr.group(1)) if hr else None,
        blood_pressure=bp.group(1) if bp else None,
        cholesterol=int(chol.group(1)) if chol else None,
        glucose=int(glu.group(1)) if glu else None,
        bmi=float(bmi.group(1)) if bmi else None,
    )

def parse_pdf(file_bytes: bytes) -> str:
    """Try direct text extraction, fallback to OCR"""
    text = ""
    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        for page in doc:
            text += page.get_text()
        doc.close()
    except Exception:
        pass

    if not text.strip():
        images = convert_from_bytes(file_bytes)
        for img in images:
            text += pytesseract.image_to_string(img)

    return text

def parse_image(file_bytes: bytes) -> str:
    img = Image.open(io.BytesIO(file_bytes))
    return pytesseract.image_to_string(img)
