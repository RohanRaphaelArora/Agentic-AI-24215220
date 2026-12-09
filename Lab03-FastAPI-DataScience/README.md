# Student Performance Analysis API — Lab 3

**Student:** Rohan Raphael Arora
**Registration number:** 24215220
**Course:** BDA403-6N — Agentic AI

## Problem and objectives

This REST API summarizes student marks using Pandas. It demonstrates GET and POST routes, Pydantic input validation, descriptive statistics, identifying weakest subjects, error handling, and automatically generated OpenAPI documentation. The included CSV contains synthetic sample marks only.

An optional `/explain` route uses NVIDIA's OpenAI-compatible API to explain locally computed results. The core API works without a key. Keep the NVIDIA key in a private `.env` file; never commit it.

## Quick start (Windows PowerShell)

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
uvicorn main:app --reload
```

Open `http://127.0.0.1:8000/docs` for Swagger UI, `/redoc` for ReDoc, and `/openapi.json` for the generated specification. The checked-in `openapi.json` was generated from the current application schema.

## Endpoints

| Method | Path | Action |
|---|---|---|
| GET | `/` | Welcome and documentation links |
| GET | `/health` | Health check |
| POST | `/analyze` | Mean, median, high/low marks, weakest subject(s), and percentage |
| POST | `/analyze/csv` | Analyze `data/sample_marks.csv` |
| POST | `/explain` | Optional NVIDIA explanation of computed statistics |

Example `/analyze` body:

```json
{"records":[{"subject":"Mathematics","mark":78},{"subject":"Statistics","mark":64},{"subject":"Python","mark":91}]}
```

Marks must be numbers from 0 to 100. Invalid values and empty input receive HTTP 422. The optional NVIDIA route returns HTTP 503 when no key is configured and HTTP 502 for an upstream failure.

## Optional NVIDIA setup

Copy `.env.example` to `.env`, then replace the placeholder with your own `NVIDIA_API_KEY`. `.env` is ignored by Git. Do not share it, upload it, or put the key in source or screenshots.

## Verification and evidence

Run `.venv\Scripts\python.exe -m pytest -q` from this folder. **Verified: 5 tests passed in the project virtual environment.** Live Swagger UI checks also returned HTTP 200 for valid analysis and HTTP 422 for an out-of-range mark. Genuine screenshots are saved in `screenshots/`, and the observed response bodies are recorded in `evidence/verified_api_outputs.json`. The optional NVIDIA call returned provider HTTP 404 (surfaced by the app as HTTP 502); see `evidence/nvidia_api_test.json`.

## Reflection

A reflection draft is in `reflection.md`. Revise it in your own words based on your own exploration before submitting.
