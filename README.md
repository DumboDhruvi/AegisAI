# AegisAI — AI Reliability & Evaluation Platform

[![CI](https://github.com/DumboDhruvi/AegisAI/actions/workflows/ci.yml/badge.svg)](https://github.com/DumboDhruvi/AegisAI/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35%2B-FF4B4B.svg)](https://streamlit.io/)
[![Release](https://img.shields.io/github/v/release/DumboDhruvi/AegisAI)](https://github.com/DumboDhruvi/AegisAI/releases)

**AegisAI** is an enterprise-grade evaluation, RAG testing, benchmarking, and reliability platform for LLM and agentic AI systems. It ships with a modular FastAPI backend, an interactive Streamlit dashboard, strict Pydantic domain models, and offline deterministic fallbacks so every workflow runs cleanly without external API keys.

> 📖 **Docs & Landing Page:** [https://dumbodhruvi.github.io/AegisAI/](https://dumbodhruvi.github.io/AegisAI/)

---

## Key Features

- **Evaluation Dataset Validation (M1):** Load JSON/JSONL evaluation datasets, enforce strict schema rules with Pydantic v2, tag cases, and isolate malformed rows with structured error reasons.
- **Modular RAG Pipeline (M2):** Document parser, configurable text chunker, pluggable embedding providers (with deterministic offline fallback), cosine-similarity in-memory vector store, and grounded LLM synthesis.
- **Concurrent Evaluation Engine (M3):** Evaluate single cases or concurrent batches across **Faithfulness**, **Correctness**, and **Answer Relevance** with customizable pass/fail thresholds, weighted composite scoring, and LLM-judge interfaces.
- **Interactive Streamlit Dashboard:** Explore platform metrics, validate datasets, ingest/query the RAG playground, and run single/batch evaluations locally with zero setup friction.
- **Quality & CI/CD Built-In:** Automated GitHub Actions running `ruff check`, `ruff format --check`, strict `mypy`, and `pytest` (including Streamlit `AppTest` smoke tests).

---

## Architecture

```mermaid
flowchart LR
    UI["Streamlit Dashboard (app.py)"] --> Services
    Client["REST Clients / CI"] --> API["FastAPI (/api/v1)"]
    API --> Services["Application Services"]
    subgraph Services
        DL["DatasetLoader"]
        RAG["RagPipeline"]
        EE["EvaluationEngine"]
    end
    RAG --> Parser["DocumentParser & TextChunker"]
    RAG --> Vec["VectorStore & Embeddings"]
    RAG --> LLM["LlmProvider (Mock / Live)"]
    EE --> Eval["Deterministic & LLM-Judge Evaluators"]
```

### Project Structure

```text
app.py                          # Interactive Streamlit dashboard (offline-ready)
src/aegis/
  api/                          # FastAPI app & v1 routers (datasets, rag, evaluate)
  services/                     # DatasetLoader, RagPipeline, EvaluationEngine, evaluators
  domain/                       # Pure Pydantic domain models & metric enums
  infrastructure/               # Embeddings, LLM providers, vector store adapters
  core/                         # pydantic-settings configuration
tests/
  unit/                         # Unit tests (evaluators, chunker, parser, vector store, config)
  integration/                  # FastAPI route tests & Streamlit AppTest smoke tests
evaluation/datasets/v1/         # Bundled sample evaluation dataset
docs/
  index.html                    # GitHub Pages landing & docs site
  adr/                          # Architectural Decision Records (ADR-001 to ADR-004)
  roadmap.md                    # 15-module platform roadmap
  limitations.md                # Known limitations
```

---

## Quickstart

### 1. Install

```bash
git clone https://github.com/DumboDhruvi/AegisAI.git
cd AegisAI
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,ui]"
```

### 2. Run the Interactive Dashboard (Offline Demo)

No API key is required — AegisAI defaults to deterministic embeddings, mock LLM synthesis, and deterministic evaluators.

```bash
streamlit run app.py
```

### 3. Run the FastAPI Server

```bash
uvicorn aegis.api.main:app --reload
```

Open interactive OpenAPI docs at `http://localhost:8000/docs`.

### 4. API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/health` | Service health check, environment, and version |
| `POST` | `/api/v1/datasets/validate` | Validate structured evaluation case records |
| `POST` | `/api/v1/datasets/validate-raw` | Parse & validate raw JSON/JSONL dataset strings |
| `POST` | `/api/v1/rag/ingest` | Parse, chunk, embed, and index documents |
| `POST` | `/api/v1/rag/query` | Retrieve top-K chunks and synthesize an answer |
| `GET` | `/api/v1/rag/stats` | Current vector index statistics |
| `POST` | `/api/v1/evaluate/case` | Evaluate a single question/answer/context case |
| `POST` | `/api/v1/evaluate/batch` | Concurrently evaluate a batch with pass-rate summary |
| `GET` | `/api/v1/evaluate/metrics` | List active metrics and default thresholds |

---

## Configuration

Copy `.env.example` to `.env` to override defaults:

| Variable | Default | Description |
| --- | --- | --- |
| `AEGIS_ENV` | `development` | Runtime environment (`development`, `testing`, `staging`, `production`) |
| `AEGIS_LOG_LEVEL` | `INFO` | Logging verbosity |
| `AEGIS_HOST` / `AEGIS_PORT` | `0.0.0.0` / `8000` | API server bind host and port |
| `OPENAI_API_KEY` | *(empty)* | Optional OpenAI key for live embeddings/LLM-judge |
| `GEMINI_API_KEY` | *(empty)* | Optional Gemini key for live evaluation |
| `ANTHROPIC_API_KEY` | *(empty)* | Optional Anthropic key for live evaluation |
| `EMBEDDING_PROVIDER` | `openai` | Configured embedding backend identifier |
| `EMBEDDING_MODEL` | `text-embedding-3-small` | Configured embedding model |
| `EMBEDDING_DIMENSIONS` | `1536` | Vector dimension size |
| `DEFAULT_EVALUATION_TEMPERATURE` | `0.0` | Default temperature for LLM-based evaluators |
| `MAX_EVALUATION_RETRIES` | `3` | Retry count for evaluation calls |
| `EVALUATION_TIMEOUT_SECONDS` | `30` | Timeout per evaluation request |

---

## Quality Checks

```bash
ruff check src tests app.py
ruff format --check src tests app.py
mypy src tests
pytest
```

---

## Roadmap & Documentation

- [Roadmap & Backlog](docs/roadmap.md)
- [Architectural Decision Records](docs/adr/)
- [Known Limitations](docs/limitations.md)
- [Changelog](CHANGELOG.md)

---

## License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.
