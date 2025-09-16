# backend/app/utils/storage.py
import time
import uuid
from typing import Dict, Any

_STORE: Dict[str, Dict[str, Any]] = {}
_TTL_SECONDS = 60 * 60  # 1 hour default

def save_report(filename: str, raw_text: str, metrics: dict, ttl: int = _TTL_SECONDS) -> str:
    report_id = str(uuid.uuid4())
    _STORE[report_id] = {
        "filename": filename,
        "raw_text": raw_text,
        "metrics": metrics,
        "created_at": int(time.time()),
        "ttl": ttl,
    }
    return report_id

def get_report(report_id: str):
    entry = _STORE.get(report_id)
    if not entry:
        return None
    if int(time.time()) - entry["created_at"] > entry["ttl"]:
        _STORE.pop(report_id, None)
        return None
    return entry

def delete_report(report_id: str):
    _STORE.pop(report_id, None)
