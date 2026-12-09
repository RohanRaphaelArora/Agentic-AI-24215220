"""Run the free, local Lab 4 Semantic Kernel function-chain demo."""
from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

from service_wrapper import StudentPerformanceService

ROOT = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze marks with a Semantic Kernel function chain.")
    parser.add_argument("--csv", type=Path, default=ROOT / "data" / "sample_marks.csv", help="CSV file with subject,mark columns")
    args = parser.parse_args()
    try:
        csv_text = args.csv.read_text(encoding="utf-8-sig")
        result = asyncio.run(StudentPerformanceService().analyze_csv(csv_text))
    except (OSError, ValueError, RuntimeError) as exc:
        parser.exit(2, f"Workflow error: {exc}\n")

    print("SEMANTIC KERNEL FUNCTION CHAIN")
    for step in result["steps"]:
        print(f"\nStep {step['step']}: {step['function']}")
        for key, value in step.items():
            if key not in {"step", "function"}:
                print(f"  {key}: {value}")
    print("\nFINAL REPORT")
    print(result["report"])


if __name__ == "__main__":
    main()
