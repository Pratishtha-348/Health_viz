# backend/app/services/analyzer.py
from typing import Dict, Any, Tuple

# Reference ranges (simple, illustrative)
RANGES = {
    "heart_rate": (60, 100),        # bpm
    "blood_pressure_systolic": (90, 120),
    "blood_pressure_diastolic": (60, 80),
    "cholesterol": (0, 200),        # mg/dL desirable <200
    "glucose": (70, 140),           # mg/dL (post-prandial tolerant)
    "bmi": (18.5, 24.9),
}

def parse_bp(bp_str: str) -> Tuple[int,int] | None:
    try:
        parts = bp_str.split("/")
        return int(parts[0]), int(parts[1])
    except Exception:
        return None

def status_for_value(key: str, value) -> str:
    if value is None:
        return "unknown"
    if key == "blood_pressure":
        parsed = parse_bp(value)
        if not parsed:
            return "unknown"
        s, d = parsed
        if s > RANGES["blood_pressure_systolic"][1] or d > RANGES["blood_pressure_diastolic"][1]:
            return "high"
        if s < RANGES["blood_pressure_systolic"][0] or d < RANGES["blood_pressure_diastolic"][0]:
            return "low"
        return "normal"
    else:
        rng = RANGES.get(key)
        if not rng:
            # numeric keys mapped from different names
            if key == "cholesterol":
                rng = RANGES["cholesterol"]
            elif key == "glucose":
                rng = RANGES["glucose"]
            elif key == "bmi":
                rng = RANGES["bmi"]
        if rng and isinstance(value, (int, float)):
            low, high = rng
            if value < low: return "low"
            if value > high: return "high"
            return "normal"
    return "unknown"

def analyze(metrics: Dict[str, Any]) -> Dict[str, Any]:
    # Build per-metric status
    result = {}
    score = 0
    weight_total = 0
    weights = {
        "heart_rate": 1,
        "blood_pressure": 2,
        "cholesterol": 1,
        "glucose": 1,
        "bmi": 1,
    }

    for k,w in weights.items():
        val = metrics.get(k)
        # for blood_pressure key store value under 'blood_pressure'
        status = status_for_value(k, val)
        result[k] = {"value": val, "status": status}
        # scoring: normal -> full points, high/low -> 0
        if status == "normal":
            score += w
        weight_total += w

    overall_pct = int((score / weight_total) * 100) if weight_total else 0

    # Recommendations (simple rule set)
    recs = []
    if result["blood_pressure"]["status"] == "high":
        recs.append("Consult a physician about your blood pressure. Reduce salt intake and monitor daily.")
    if result["cholesterol"]["status"] == "high":
        recs.append("Consider dietary changes to lower cholesterol and consult your doctor.")
    if result["glucose"]["status"] == "high":
        recs.append("Monitor blood glucose and follow up with provider for diabetes screening.")
    if not recs:
        recs.append("Keep current lifestyle. Maintain regular exercise and balanced diet.")

    return {
        "per_metric": result,
        "overall_score": overall_pct,
        "recommendations": recs
    }
