"""Native Semantic Kernel plugin functions for student mark analysis."""
from __future__ import annotations

import json
from io import StringIO
from typing import Annotated, Any

import pandas as pd
from semantic_kernel.functions import kernel_function


class WorkflowValidationError(ValueError):
    """Raised when user-provided CSV data cannot be analyzed safely."""


class StudentPerformancePlugin:
    """Four reusable native functions used by the service wrapper."""

    @kernel_function(name="load_data", description="Read CSV text containing subject and mark columns and return its records as JSON.")
    def load_data(self, csv_text: Annotated[str, "CSV text with subject and mark columns"]) -> str:
        if not isinstance(csv_text, str) or not csv_text.strip():
            raise WorkflowValidationError("CSV input is empty.")
        if len(csv_text) > 1_000_000:
            raise WorkflowValidationError("CSV input is larger than the 1 MB limit.")
        try:
            frame = pd.read_csv(StringIO(csv_text))
        except Exception as exc:
            raise WorkflowValidationError(f"Could not read CSV: {type(exc).__name__}.") from exc
        missing = {"subject", "mark"} - set(frame.columns)
        if missing:
            raise WorkflowValidationError("CSV must contain columns: subject, mark.")
        if frame.empty:
            raise WorkflowValidationError("CSV has no data rows.")
        frame = frame[["subject", "mark"]].where(pd.notna(frame[["subject", "mark"]]), None)
        return json.dumps(frame.to_dict(orient="records"), ensure_ascii=False)

    @kernel_function(name="clean_data", description="Trim subject labels, drop incomplete rows, and reject non-numeric or out-of-range marks.")
    def clean_data(self, records_json: Annotated[str, "JSON list produced by load_data"]) -> str:
        try:
            records = json.loads(records_json)
        except (TypeError, json.JSONDecodeError) as exc:
            raise WorkflowValidationError("Loaded records are not valid JSON.") from exc
        if not isinstance(records, list) or not records:
            raise WorkflowValidationError("At least one data record is required.")
        frame = pd.DataFrame(records)
        if not {"subject", "mark"}.issubset(frame.columns):
            raise WorkflowValidationError("Each record must have subject and mark fields.")
        original_marks = frame["mark"]
        numeric_marks = pd.to_numeric(original_marks, errors="coerce")
        malformed = original_marks.notna() & numeric_marks.isna()
        if malformed.any():
            raise WorkflowValidationError("Marks must be numeric; found a non-numeric value.")
        subjects = frame["subject"].fillna("").astype(str).str.strip()
        incomplete = subjects.eq("") | numeric_marks.isna()
        dropped_rows = int(incomplete.sum())
        frame = pd.DataFrame({"subject": subjects, "mark": numeric_marks}).loc[~incomplete].copy()
        if frame.empty:
            raise WorkflowValidationError("No complete rows remain after cleaning.")
        outside = ~frame["mark"].between(0, 100, inclusive="both")
        if outside.any():
            bad_values = frame.loc[outside, "mark"].astype(float).tolist()
            raise WorkflowValidationError(f"Marks must be from 0 to 100; invalid values: {bad_values}.")
        frame["mark"] = frame["mark"].astype(float)
        cleaned = {"records": frame.to_dict(orient="records"), "dropped_rows": dropped_rows}
        return json.dumps(cleaned, ensure_ascii=False, allow_nan=False)

    @kernel_function(name="calculate_metrics", description="Calculate descriptive statistics and illustrative performance categories from cleaned mark records.")
    def calculate_metrics(self, cleaned_json: Annotated[str, "Cleaned JSON object produced by clean_data"]) -> str:
        try:
            cleaned = json.loads(cleaned_json)
            frame = pd.DataFrame(cleaned["records"])
        except (TypeError, json.JSONDecodeError, KeyError) as exc:
            raise WorkflowValidationError("Cleaned data is missing or invalid.") from exc
        if frame.empty or not {"subject", "mark"}.issubset(frame.columns):
            raise WorkflowValidationError("No valid cleaned records are available.")
        lowest = float(frame["mark"].min())
        categories = pd.cut(frame["mark"], bins=[-0.001, 49.999, 74.999, 100], labels=["Needs practice", "Progressing", "Strong"], include_lowest=True)
        summary: dict[str, Any] = {
            "records_analyzed": int(len(frame)),
            "dropped_incomplete_rows": int(cleaned.get("dropped_rows", 0)),
            "mean_mark": round(float(frame["mark"].mean()), 2),
            "median_mark": round(float(frame["mark"].median()), 2),
            "highest_mark": round(float(frame["mark"].max()), 2),
            "lowest_mark": round(lowest, 2),
            "weakest_subjects": frame.loc[frame["mark"] == lowest, "subject"].tolist(),
            "category_counts": {str(key): int(value) for key, value in categories.value_counts(sort=False).items()},
        }
        return json.dumps(summary, ensure_ascii=False, allow_nan=False)

    @kernel_function(name="generate_summary", description="Turn calculated metrics into a concise human-readable study summary without making high-stakes decisions.")
    def generate_summary(self, metrics_json: Annotated[str, "JSON summary produced by calculate_metrics"]) -> str:
        try:
            data = json.loads(metrics_json)
        except (TypeError, json.JSONDecodeError) as exc:
            raise WorkflowValidationError("Metrics are not valid JSON.") from exc
        weakest = ", ".join(data["weakest_subjects"])
        categories = ", ".join(f"{name}: {count}" for name, count in data["category_counts"].items())
        dropped = data["dropped_incomplete_rows"]
        cleanup_note = f" Incomplete rows dropped: {dropped}." if dropped else " No incomplete rows were dropped."
        return (
            f"Analyzed {data['records_analyzed']} subject records. Mean: {data['mean_mark']:.2f}; "
            f"median: {data['median_mark']:.2f}; range: {data['lowest_mark']:.2f} to {data['highest_mark']:.2f}. "
            f"Lowest-mark subject(s): {weakest}. Categories (illustrative): {categories}."
            f"{cleanup_note} Use this summary to guide review, not to make academic decisions."
        )
