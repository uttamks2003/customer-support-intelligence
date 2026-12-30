# Customer Support Intelligence Platform

A Python backend that manages support tickets, classifies them, triages them with a local language model, and answers customer questions from a help-article knowledge base. It runs entirely on a local machine with no paid services.

**All data in this project is synthetic.** The sample tickets, training data and help articles were written for this project and do not describe any real customer or company.

## Features

- **Ticket API (FastAPI):** create, list, view and update tickets, with Pydantic validation, SQLite persistence and filtering by status, category and priority.
- **Data analysis (Pandas):** cleaning of missing and invalid values, with rows flagged rather than silently dropped.
- **Classifier (scikit-learn):** TF-IDF character n-grams with logistic regression, evaluated against a most-frequent baseline on held-out phrasings.
- **Triage (Ollama, `llama3.2:3b`):** returns category, sentiment, priority and a draft reply as validated JSON. Falls back to the classifier on timeout, connection error or invalid output.
- **Help-article Q&A (RAG):** retrieves the most relevant article passages with sentence embeddings, answers only from them, cites sources, and reports when the articles do not cover a question.
- **Dashboard (Streamlit):** ticket list with filters, a triage panel and a help-article Q&A panel. It calls the API and contains no business logic.

## Requirements

- Python 3.11 or newer (developed on 3.12)
- [Ollama](https://ollama.com) with the `llama3.2:3b` model (about 2 GB)
- About 6 GB of free RAM while the model runs
- Internet access on the first run, to download the embedding model (`all-MiniLM-L6-v2`, about 90 MB)

## Setup

From the project root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Install and prepare Ollama:

```powershell
ollama pull llama3.2:3b
```

## Run order

Run these steps in order the first time. Each step depends on the one before it.

1. **Generate the synthetic classifier data**

   ```powershell
   .\.venv\Scripts\python.exe scripts\generate_synthetic_tickets.py
   ```

2. **Train and evaluate the classifier.** This writes `models/ticket_classifier.joblib` and the reports in `reports/`.

   ```powershell
   .\.venv\Scripts\python.exe train_classifier.py
   ```

3. **Start the API.** Leave this terminal open. On first start it creates `support.db`, seeds the 9 valid sample tickets, and loads the help-article index, which takes a few seconds.

   ```powershell
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
   ```

   The API documentation is at `http://127.0.0.1:8000/docs`.

4. **Start the dashboard** in a second terminal. The API must already be running.

   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run dashboard.py
   ```

   Open `http://localhost:8501` if it does not open automatically.

Ollama must be running for triage and for the language-model part of help-article answers. If it is not running, triage falls back to the classifier, and help-article questions are answered as "not covered" when the model cannot respond.

Optional: the Pandas analysis of the raw sample is run with

```powershell
.\.venv\Scripts\python.exe run_analysis.py
```

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m ruff check .
```

The tests do not need Ollama running. The language-model calls are replaced with fakes. The retrieval tests load the embedding model, so the first run is slower.

## Results

| Model | Held-out accuracy | Notes |
|---|---|---|
| Most-frequent baseline | 0.167 | Always predicts one class |
| TF-IDF word n-grams | 0.633 | Misses word-form variation |
| TF-IDF character n-grams (kept) | 0.783 | Test set has 24 distinct sentences |

Scores are on synthetic data. Test sentences were held out from training, so the score measures generalisation to new wording, not performance on real tickets. The full experiments and error analysis are in [docs/classifier_notes.md](docs/classifier_notes.md). The retrieval evaluation and threshold decisions are in [docs/rag_notes.md](docs/rag_notes.md). The Pandas findings are in [docs/analysis_findings.md](docs/analysis_findings.md).

## Known limitations

- **Synthetic data only.** Results describe the generated examples, not real customers.
- **Small evaluation sets.** The classifier test set has 24 distinct sentences. The retrieval evaluation used 5 questions.
- **Retrieval threshold is a starting value.** `MIN_SCORE = 0.35` rejects unrelated questions but cannot separate a related topic from an answer the articles do not contain. The language model's "not found" reply is a second check that depends on model behaviour.
- **Citation margin is a heuristic.** Sources are limited to articles within 0.10 of the best match, chosen from one example.
- **Cold-start latency.** The first triage call can exceed the 20-second timeout while the model loads, and falls back as designed.
- **Startup time.** The API loads the embedding model at startup, which adds a few seconds.
- **Fallback reply is a fixed template** and should be reviewed before any real use.
- **Not production-ready.** There is no authentication, no rate limiting, and the database is local SQLite.
- **Docker not verified.** The project was developed and tested on Windows without Docker. It runs locally with the commands in Run order.

## Project structure

```
app/                 API, database, models, schemas, analysis, classifier, triage, RAG
data_sample/         sample tickets, synthetic training data, help articles
docs/                analysis, classifier and RAG notes
reports/             classifier report and misclassified examples
scripts/             synthetic data generator and error-explanation tools
tests/               pytest suites for each module
dashboard.py         Streamlit dashboard
train_classifier.py  trains and evaluates the classifier
run_analysis.py      Pandas analysis of the raw sample
```

## Licence

Personal portfolio project. All sample data is synthetic.
