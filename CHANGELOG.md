# Changelog

All notable changes to **AegisAI** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-21

### Added
- **Interactive Streamlit Dashboard (`app.py`)** providing offline-ready UI workflows for:
  - Platform overview & active metric registry
  - Evaluation dataset validation (JSON/JSONL & bundled sample dataset) with isolated rejection diagnostics
  - RAG Pipeline playground (document ingestion, configurable `top_k` / `min_score` retrieval, latency & similarity inspection)
  - Evaluation Engine console (single-case and batch evaluation with configurable thresholds, pass/fail breakdown, and score charts)
- **Optional UI dependency group** (`[ui]`) in `pyproject.toml`.
- **Streamlit `AppTest` smoke tests** in `tests/integration/test_dashboard.py`.
- **GitHub Actions CI workflow** (`.github/workflows/ci.yml`) running `ruff check`, `ruff format --check`, `mypy`, and `pytest` across Python 3.11 and 3.12.
- **GitHub Pages landing page** (`docs/index.html`) documenting architecture, features, API endpoints, and quickstart usage.
- **MIT `LICENSE`** file and comprehensive flagship `README.md` with badges, Mermaid architecture diagram, API reference, and configuration docs.

## [0.1.0] - 2026-12-21

### Added
- **M1 — Evaluation Dataset**: Domain models (`EvaluationCase`, `EvaluationDataset`, `RejectedCase`), `DatasetLoader` service, JSON/JSONL validation API (`/api/v1/datasets`), and bundled `v1` sample dataset.
- **M2 — RAG Application**: Document parser, text chunker, deterministic offline embedding provider, in-memory vector store, mock LLM provider, `RagPipeline` orchestrator, and API endpoints (`/api/v1/rag`).
- **M3 — Evaluation Engine**: Core metric models, deterministic evaluators (`LexicalFaithfulnessEvaluator`, `F1CorrectnessEvaluator`, `KeywordRelevanceEvaluator`), LLM-judge evaluator interfaces, concurrent `EvaluationEngine`, and API endpoints (`/api/v1/evaluate`).
- Architectural Decision Records (`ADR-001` through `ADR-004`), roadmap, limitations, and engineering standards.
