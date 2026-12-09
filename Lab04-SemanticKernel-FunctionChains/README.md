# Lab 4 — Semantic Kernel Function Chains

**B.Sc. Data Science — Third Year**  
**Student:** Rohan Raphael Arora  
**Registration number:** 24215220  
**Application:** Student performance analysis

## Problem and objective

Manually loading, cleaning, calculating, and summarizing marks repeats the same steps and makes it easier to miss incomplete or invalid values. This local service automates those steps with Microsoft Semantic Kernel. It uses synthetic marks, drops incomplete rows, rejects malformed or out-of-range marks, calculates statistics, and produces a short report. No cloud model, paid subscription, or API key is needed. Performance categories are illustrative study-review labels only; they are not academic decisions.

## Dataset

`data/sample_marks.csv` contains four synthetic subject marks and one row with a missing mark. The incomplete row demonstrates cleaning and is excluded from the calculations. No real student records are included.

## Function chain architecture

```mermaid
flowchart LR
    A[CSV text] --> B[load_data]
    B -->|records JSON| C[clean_data]
    C -->|validated records JSON| D[calculate_metrics]
    D -->|metrics JSON| E[generate_summary]
    E --> F[Final report]
    K[Semantic Kernel service wrapper] -. registers and invokes .-> B
    K -. sequentially passes each result .-> C
    K -. sequentially passes each result .-> D
    K -. sequentially passes each result .-> E
```

## Functions and service wrapper

Four native Python functions are decorated with `@kernel_function` and registered together as the `StudentPerformance` plugin. The `StudentPerformanceService` creates a `Kernel`, registers the plugin, calls each function with `KernelArguments`, and passes each JSON result to the next function. It returns every step, the metrics, and the final report.

| Function | Purpose | Data passed onward |
|---|---|---|
| `load_data` | Read and validate CSV structure | Records as JSON |
| `clean_data` | Trim labels, drop incomplete rows, reject malformed/out-of-range marks | Cleaned records and dropped-row count |
| `calculate_metrics` | Use Pandas to calculate mean, median, range, weakest subject, and illustrative categories | Metrics as JSON |
| `generate_summary` | Format a readable report from metrics | Final text |

The wrapper is explicit and deterministic: the program chooses the order, and no LLM function-calling service is configured. This keeps the project free and makes the data handoff easy to inspect.

## Install and run (Windows PowerShell)

```powershell
cd Lab04-SemanticKernel-FunctionChains
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

Use another CSV with `python main.py --csv path\to\marks.csv`. It must have `subject` and `mark` columns. Marks must be numeric values between 0 and 100. To use this environment in VS Code/Jupyter, select the `.venv` Python kernel and open `Lab04_Semantic_Kernel_Function_Chains.ipynb`.

Run tests with `python -m pytest -q tests`. The notebook also demonstrates calling individual functions, running the full chain, inspecting intermediate values, comparing with a manual mean, and checking invalid input.

## Observed sample run

The sample CSV loaded 5 rows. Cleaning retained 4 and dropped 1 incomplete row. The chain calculated mean **76.25**, median **75.00**, highest **91**, lowest **64**, and weakest subject **Statistics**. Category counts were 2 Progressing, 2 Strong, and 0 Needs practice. The manually calculated mean for the four complete rows is also 76.25. The workflow outputs are saved in `outputs/workflow_results.json`; test outcomes are in `outputs/test_results.txt`.

## Testing, limits, and learning

Six automated tests cover plugin registration, independent native functions, sequential Semantic Kernel invocation, missing data, invalid marks, and missing columns. The categories use simple, documented thresholds and are for practice guidance only. A larger version could process multiple learners or files, add charts, and optionally connect a reviewed explanation model. Real student data should be anonymized and handled with consent.

**Official reference:** [Microsoft Semantic Kernel — native plugins for Python](https://learn.microsoft.com/en-us/semantic-kernel/concepts/plugins/adding-native-plugins?pivots=programming-language-python).
