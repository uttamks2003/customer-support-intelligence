import os

# Ollama endpoint and model used for triage and help-article answers
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
LLM_MODEL = os.getenv("LLM_MODEL", "llama3.2:3b")

# Below this similarity, help articles are treated as not answering the question
RAG_MIN_SCORE = float(os.getenv("RAG_MIN_SCORE", "0.35"))

# Where the Streamlit dashboard finds the API
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

# DATABASE_URL is read in app/database.py, so it is not repeated here