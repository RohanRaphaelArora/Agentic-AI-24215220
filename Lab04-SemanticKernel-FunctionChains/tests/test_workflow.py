import asyncio
import json
from pathlib import Path

import pytest

from plugins.student_performance import StudentPerformancePlugin, WorkflowValidationError
from service_wrapper import StudentPerformanceService

SAMPLE = Path(__file__).parents[1] / "data" / "sample_marks.csv"


def test_semantic_kernel_registers_four_native_functions():
    service = StudentPerformanceService()
    plugin = service.kernel.plugins[service.plugin_name]
    assert len(plugin.functions) == 4
    assert {f.name for f in plugin.functions.values()} == {"load_data", "clean_data", "calculate_metrics", "generate_summary"}


def test_each_native_function_can_run_independently():
    plugin = StudentPerformancePlugin()
    loaded = plugin.load_data("subject,mark\nMath,80\nStats,60\n")
    cleaned = plugin.clean_data(loaded)
    metrics = json.loads(plugin.calculate_metrics(cleaned))
    report = plugin.generate_summary(json.dumps(metrics))
    assert metrics["mean_mark"] == 70.0
    assert "Lowest-mark subject(s): Stats" in report


def test_full_kernel_function_chain_and_intermediate_data_flow():
    csv_text = SAMPLE.read_text(encoding="utf-8")
    result = asyncio.run(StudentPerformanceService().analyze_csv(csv_text))
    assert [step["function"] for step in result["steps"]] == ["load_data", "clean_data", "calculate_metrics", "generate_summary"]
    assert result["steps"][0]["records_loaded"] == 5
    assert result["steps"][1]["records_retained"] == 4
    assert result["steps"][1]["rows_dropped"] == 1
    assert result["metrics"]["mean_mark"] == 76.25
    assert "Incomplete rows dropped: 1" in result["report"]


def test_out_of_range_mark_is_rejected():
    csv_text = "subject,mark\nMath,120\n"
    with pytest.raises(WorkflowValidationError, match="0 to 100"):
        asyncio.run(StudentPerformanceService().analyze_csv(csv_text))


def test_missing_required_column_is_rejected():
    with pytest.raises(WorkflowValidationError, match="subject, mark"):
        asyncio.run(StudentPerformanceService().analyze_csv("name,score\nMath,80\n"))


def test_non_numeric_mark_is_rejected_not_silently_dropped():
    with pytest.raises(WorkflowValidationError, match="non-numeric"):
        asyncio.run(StudentPerformanceService().analyze_csv("subject,mark\nMath,abc\n"))
