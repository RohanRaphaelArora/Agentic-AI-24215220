from __future__ import annotations

import os
from pathlib import Path
from typing import Annotated

import httpx
import pandas as pd
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
load_dotenv(ROOT.parent / ".env")  # Also supports a private key stored in the parent Agentic AI folder

app = FastAPI(
    title="Student Performance Analysis API",
    description=(
        "A small data science service for validating student marks, "
        "summarising performance, and identifying subjects for review. "
        "The NVIDIA-powered explanation endpoint is optional."
    ),
    version="1.0.0",
)


class MarkRecord(BaseModel):
    subject: Annotated[str, Field(min_length=1, max_length=80)]
    mark: Annotated[float, Field(ge=0, le=100)]


class AnalysisRequest(BaseModel):
    records: Annotated[list[MarkRecord], Field(min_length=1, max_length=100)]


@app.get("/", tags=["General"])
def home():
    return {"service": app.title, "docs": "/docs", "openapi": "/openapi.json"}


@app.get("/health", tags=["General"])
def health():
    return {"status": "ok"}


@app.post("/analyze", tags=["Analysis"])
def analyze(payload: AnalysisRequest):
    """Calculate descriptive statistics and identify the lowest-mark subject(s)."""
    frame = pd.DataFrame([item.model_dump() for item in payload.records])
    mean_mark = float(frame["mark"].mean())
    lowest = float(frame["mark"].min())
    weakest = frame.loc[frame["mark"] == lowest, "subject"].tolist()
    return {
        "subject_count": int(frame["subject"].nunique()),
        "record_count": int(len(frame)),
        "mean_mark": round(mean_mark, 2),
        "median_mark": round(float(frame["mark"].median()), 2),
        "highest_mark": round(float(frame["mark"].max()), 2),
        "lowest_mark": round(lowest, 2),
        "weakest_subjects": weakest,
        "overall_percentage": round(float(frame["mark"].sum() / len(frame)), 2),
    }


@app.post("/analyze/csv", tags=["Analysis"])
def analyze_csv():
    """Analyze the included sample CSV dataset."""
    data_path = ROOT / "data" / "sample_marks.csv"
    if not data_path.exists():
        raise HTTPException(status_code=404, detail="Sample dataset was not found.")
    frame = pd.read_csv(data_path)
    if not {"subject", "mark"}.issubset(frame.columns):
        raise HTTPException(status_code=422, detail="CSV must contain subject and mark columns.")
    if frame.empty or frame["mark"].isna().any() or not frame["mark"].between(0, 100).all():
        raise HTTPException(status_code=422, detail="CSV marks must be numeric values from 0 to 100.")
    request = AnalysisRequest(records=[MarkRecord(subject=str(row.subject), mark=float(row.mark)) for row in frame.itertuples()])
    return analyze(request)


@app.post("/explain", tags=["Optional NVIDIA AI"])
async def explain(payload: AnalysisRequest):
    """Optionally ask NVIDIA's OpenAI-compatible endpoint to explain computed stats."""
    api_key = os.getenv("NVIDIA_API_KEY", "").strip()
    if not api_key:
        raise HTTPException(status_code=503, detail="Optional AI explanation is not configured. Set NVIDIA_API_KEY in a private .env file.")
    result = analyze(payload)
    model = os.getenv("NVIDIA_MODEL", "meta/llama-3.1-8b-instruct")
    base_url = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
    prompt = (
        "Explain these student mark statistics in supportive, concise language. "
        "Do not infer ability or make high-stakes decisions. Suggest one practical study step. "
        f"Statistics: {result}"
    )
    try:
        async with httpx.AsyncClient(timeout=45) as client:
            response = await client.post(
                f"{base_url.rstrip('/')}/chat/completions",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json={"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.2, "max_tokens": 300},
            )
            response.raise_for_status()
            answer = response.json()["choices"][0]["message"]["content"]
    except (httpx.HTTPError, KeyError, IndexError, ValueError) as exc:
        raise HTTPException(status_code=502, detail=f"NVIDIA explanation request failed: {type(exc).__name__}") from exc
    return {"analysis": result, "explanation": answer, "model": model}
