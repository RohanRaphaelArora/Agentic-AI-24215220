"""Orchestrate the Semantic Kernel function chain and expose intermediate results."""
from __future__ import annotations

import json
from typing import Any

from semantic_kernel import Kernel
from semantic_kernel.functions import KernelArguments

from plugins.student_performance import StudentPerformancePlugin, WorkflowValidationError


class StudentPerformanceService:
    """Runs load → clean → calculate → summarize through Semantic Kernel."""

    def __init__(self) -> None:
        self.kernel = Kernel()
        self.plugin_name = "StudentPerformance"
        self.plugin = StudentPerformancePlugin()
        self.kernel.add_plugin(self.plugin, plugin_name=self.plugin_name)

    async def _invoke(self, function_name: str, **arguments: str) -> str:
        result = await self.kernel.invoke(
            plugin_name=self.plugin_name,
            function_name=function_name,
            arguments=KernelArguments(**arguments),
        )
        if result is None:
            raise RuntimeError(f"Semantic Kernel returned no result for {function_name}.")
        return str(result)

    async def analyze_csv(self, csv_text: str) -> dict[str, Any]:
        """Run each plugin function in order, passing its output to the next."""
        try:
            loaded_json = await self._invoke("load_data", csv_text=csv_text)
            loaded = json.loads(loaded_json)
            cleaned_json = await self._invoke("clean_data", records_json=loaded_json)
            cleaned = json.loads(cleaned_json)
            metrics_json = await self._invoke("calculate_metrics", cleaned_json=cleaned_json)
            metrics = json.loads(metrics_json)
            report = await self._invoke("generate_summary", metrics_json=metrics_json)
        except Exception as exc:
            cause: BaseException | None = exc
            while cause is not None:
                if isinstance(cause, WorkflowValidationError):
                    raise cause
                cause = cause.__cause__ or cause.__context__
            raise RuntimeError(f"Workflow failed in Semantic Kernel: {type(exc).__name__}: {exc}") from exc

        return {
            "steps": [
                {"step": 1, "function": "load_data", "records_loaded": len(loaded)},
                {"step": 2, "function": "clean_data", "records_retained": len(cleaned["records"]), "rows_dropped": cleaned["dropped_rows"]},
                {"step": 3, "function": "calculate_metrics", "output": metrics},
                {"step": 4, "function": "generate_summary", "output": report},
            ],
            "metrics": metrics,
            "report": report,
        }
