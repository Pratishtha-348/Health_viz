import io
import re
from typing import Dict

from PIL import Image
import fitz  # PyMuPDF
import pytesseract

def extract_text_from_pdf_bytes(content: bytes) -> str:
    doc = fitz.open(stream=content, filetype="pdf")
    text = []
    for page in doc:
        text.append(page.get_text())
    return "\n".join(text)

def extract_text_from_image_bytes(content: bytes) -> str:
    image = Image.open(io.BytesIO(content)).convert("RGB")
    return pytesseract.image_to_string(image)

def extract_text_from_file(content: bytes, filename: str) -> str:
    lower = filename.lower()
    if lower.endswith(".pdf"):
        return extract_text_from_pdf_bytes(content)
    if lower.endswith((".png", ".jpg", ".jpeg", ".tiff", ".bmp")):
        return extract_text_from_image_bytes(content)
    # fallback assume text
    try:
        return content.decode("utf-8", errors="ignore")
    except Exception:
        return ""

# --- Basic rule-based extractor for common metrics ---
def parse_metrics_from_text(text: str) -> Dict:
    t = text.replace("\n", " ").lower()

    # Blood pressure pattern 120/80
    bp_match = re.search(r"\b(\d{2,3}\/\d{2,3})\b", t)
    blood_pressure = bp_match.group(1) if bp_match else "120/80"

    # Heart rate pattern 72 bpm or just standalone 60-120 near bpm
    hr_match = re.search(r"(\b\d{2,3})\s?bpm\b", t)
    if not hr_match:
        hr_match = re.search(r"heart rate[:\s]*?(\d{2,3})", t)
    heart_rate = int(hr_match.group(1)) if hr_match else 72

    # Temperature pattern like 98.6 F or 37 C
    temp_match = re.search(r"(\d{2,3}\.?\d?)\s?°?\s?(f|c)\b", t)
    if temp_match:
        temp_val = float(temp_match.group(1))
        unit = temp_match.group(2)
        if unit == "c":
            temperature_f = temp_val * 9/5 + 32
        else:
            temperature_f = temp_val
        temperature = round(temperature_f, 1)
    else:
        # numeric near 'temperature'
        temp_match2 = re.search(r"temperature[:\s]*?(\d{2,3}\.?\d?)", t)
        temperature = float(temp_match2.group(1)) if temp_match2 else 98.6

    # Blood sugar pattern mg/dl or mmol/L
    sugar_match = re.search(r"(\d{2,3,4})\s?mg\/dl", t)
    if not sugar_match:
        sugar_match = re.search(r"blood sugar[:\s]*?(\d{2,3,4})", t)
    sugar = int(sugar_match.group(1)) if sugar_match else 95

    # Return structured metrics and simple status placeholders
    return {
        "blood_pressure": {"value": blood_pressure, "status": "unknown"},
        "heart_rate": {"value": heart_rate, "status": "unknown", "unit": "bpm"},
        "temperature_f": {"value": temperature, "status": "unknown", "unit": "°F"},
        "blood_sugar": {"value": sugar, "status": "unknown", "unit": "mg/dL"},
    }
