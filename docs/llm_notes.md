# Day 7 LLM Notes

Uttam Kumar · Customer Support Intelligence Platform

## Setup

- Machine: Windows, 16 GB RAM (about 6 GB free at setup)
- Ollama version: 0.40.26
- Model: llama3.2:3b (2.0 GB), pulled locally
- Download speed was slow (47 KB/s), so the pull took several minutes.
- Local API check: httpx POST to http://localhost:11434/api/generate returned 200 and "ready."

## Observations

(to fill in as you test: response time per ticket, any malformed JSON, failure cases)

## Live run

- Ticket: "I was charged twice for my order and want my money back"
- Result: category billing, sentiment negative, priority high, source llm
- Timing: 5.2 s for a minimal JSON request. The first triage call timed out at 20 s (cold start, model loading into memory). Subsequent calls are within the timeout.
- Decision: keep TIMEOUT_SECONDS = 20. Fallback path verified separately.
