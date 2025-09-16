# backend/app/routes/chat.py

import os
import requests
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.utils.storage import get_report

router = APIRouter()

# Env vars
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

class ChatRequest(BaseModel):
    report_id: str
    query: str

class ChatResponse(BaseModel):
    answer: str
    source_snippet: Optional[str] = None

@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=500, detail="Gemini API key not configured")

    report = get_report(req.report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found or expired")

    metrics = report["metrics"]
    raw_text = report["raw_text"][:2000]  # limit context

    system = (
        "You are a health data assistant. Use the metrics and report snippet to answer. "
        "Be clear and concise. Always remind: this is not medical advice."
    )
    user_input = (
        f"Metrics: {metrics}\n\n"
        f"Report snippet:\n{raw_text}\n\n"
        f"User question: {req.query}"
    )

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateText"
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {GEMINI_API_KEY}"}
    payload = {
        "prompt": {
            "context": system,
            "messages": [{"author": "user", "content": user_input}],
        },
        "temperature": 0.2,
        "candidateCount": 1,
        "topP": 0.9,
    }

    resp = requests.post(url, json=payload, headers=headers)
    if resp.status_code != 200:
        raise HTTPException(status_code=resp.status_code, detail=f"Gemini API error: {resp.text}")

    try:
        data = resp.json()
        answer = data["candidates"][0]["output"]["content"]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gemini response parse error: {e}")

    return ChatResponse(answer=answer.strip(), source_snippet=raw_text)
