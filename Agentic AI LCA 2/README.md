# Agentic AI LCA 2 — Student Performance Agent

**Student:** Rohan Raphael Arora  
**Registration number:** 24215220  
**Course:** BDA403-6N — Agentic AI

This submission designs and evaluates a student performance agent. The agent uses a Groq-hosted language model to interpret a request, selects from validated Python calculation tools, and explains the returned results. Marks are entered by the user and validated locally (0–100); the notebook does not save student records.

## Submission contents

- `Student_Performance_Agent_Submission.ipynb` — runnable notebook with setup, user-entered marks, Groq API connection, agent/tool experiments, five challenge scenarios, evaluation, critical-thinking answers, and reflection.
- `24215220_Rohan_Raphael_Arora_AI_Agent_Report.pdf` — formatted report.
- `architecture.png` and `architecture.svg` — architecture diagram.
- `evidence/native_function_checks.png` — screenshot of deterministic local tool checks. The notebook contains the recorded live API outputs from its executed run.
- `.env.example` — safe key-name template only.

## Run the notebook

1. Install Jupyter and open `Student_Performance_Agent_Submission.ipynb`.
2. Create a private `.env` file beside the notebook with `GROQ_API_KEY=your_actual_key`.
3. Run the setup and connection cells, then enter your own subject marks in the input cell.
4. Run the remaining experiment cells and review the actual responses before submitting.

Never commit `.env` or share your API key. The repository ignores `.env` files. The API key is not included in this submission.

## Reproducibility and evidence

The notebook contains outputs from the recorded execution, including the live connection and challenge scenarios. API output can vary between runs as the hosted model may change; rerun with your own key and retain only results you personally reviewed. Do not treat the example marks as personal academic records.
