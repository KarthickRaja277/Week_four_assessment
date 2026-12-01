# Week 4 – GenAI Application Development Assessment

This repository contains starter implementations for all four assessment tasks.

## Setup (Windows PowerShell)

```powershell
cd week4_assessment_complete
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and add your Gemini API key. Never commit `.env`.

## Task 1 – Prompt engineering and golden dataset

```powershell
python -m task_1_prompt_engineering.run_eval
```

The evaluator runs both prompts at temperature 0 against the 12 examples and prints measured accuracy. The requested 8/12 and 11/12 are assessment targets, not hard-coded results; actual results depend on the selected model and model version. Commit prompt versions separately when you have measured them.

## Task 2 – Structured output

```powershell
python -m task_2_structured_output.extractor
```

Extracts the five sample tickets, validates with Pydantic, and retries up to three times with validation feedback.

## Task 3 – Tool calling

```powershell
python -m task_3_tool_calling.app
```

Then open http://127.0.0.1:8001/docs. The demo question is:
`Which plan is customer 2 on and where is order 1042?`

## Task 4 – RAG Assistant API

1. Put the supplied assessment PDF at `task_4_rag_assistant/documents/product_manual.pdf`.
2. Start the API:

```powershell
uvicorn task_4_rag_assistant.app.main:app --reload --port 8000
```

3. Open http://127.0.0.1:8000/docs.
4. Call `POST /ingest` once, then test `POST /ask`, `/classify`, and `/chat`.

The PDF was not included in this generated package because it was not provided in the conversation. RAG ingestion will return a clear error until you add the actual manual.

## Task 4 test strategy and failure analysis

Use the six answerable and four unanswerable questions in `task_4_rag_assistant/rag_questions.json`. Record actual responses in `testing/rag_test_results.csv`. For every incorrect answer, classify it as:
- Retrieval failure: the required fact is absent from the retrieved top-3 chunks.
- Generation failure: the fact is present in retrieved context but the model does not answer faithfully.

The RAG implementation uses a similarity threshold and an explicit context-only prompt as safeguards. Tune the threshold only after inspecting the manual and test results.

## Important notes

- No API keys are included. Add your own key to `.env`.
- Do not commit secrets, local databases, Chroma data, or virtual environments.
- The sample CRM and order records are mock assessment data.
- Accuracy and expected sample answers must be measured, not fabricated.
