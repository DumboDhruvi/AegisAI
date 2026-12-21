"""Interactive Streamlit dashboard for AegisAI — AI Reliability & Evaluation Platform.

Runs completely offline by default using deterministic embeddings, mock LLM synthesis,
and deterministic evaluation metrics so users can explore every workflow without API keys.
"""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any

import streamlit as st

from aegis.core.config import settings
from aegis.domain.models.evaluation import EvaluationInput, EvaluationResult, MetricType
from aegis.domain.models.rag import Document
from aegis.services.dataset_loader import DatasetLoader
from aegis.services.evaluation_engine import EvaluationEngine
from aegis.services.rag_pipeline import RagPipeline

SAMPLE_DATASET_PATH = (
    Path(__file__).resolve().parent / "evaluation" / "datasets" / "v1" / "sample_eval_cases.json"
)

SAMPLE_DOCS: list[dict[str, Any]] = [
    {
        "id": "policy-returns",
        "content": (
            "Standard return policy allows returns within 30 days of delivery. "
            "Holiday Exception: Items purchased between November 15 and December 31 "
            "may be returned through January 31 of the following year. "
            "Returned items must be unused and in original packaging with receipt."
        ),
        "metadata": {"source": "return_policy.md", "category": "policy"},
    },
    {
        "id": "policy-shipping",
        "content": (
            "Domestic returns include prepaid shipping labels for eligible returns. "
            "International shipping fees, customs duties, and brokerage taxes are "
            "strictly non-refundable upon return."
        ),
        "metadata": {"source": "shipping_policy.md", "category": "finance"},
    },
    {
        "id": "docs-security",
        "content": (
            "API keys authenticate programmatic requests to AegisAI endpoints. "
            "To revoke a key, open Settings > API Keys, locate the specific key identifier, "
            "and select 'Revoke'. Key invalidation is instantaneous and cannot be undone."
        ),
        "metadata": {"source": "security_guide.md", "category": "security"},
    },
    {
        "id": "docs-embeddings",
        "content": (
            "AegisAI evaluation engine decouples metric computation from embedding backends. "
            "Metrics can be configured with local embeddings (HuggingFace transformers, Ollama), "
            "deterministic offline embeddings, or cloud providers (OpenAI, Gemini)."
        ),
        "metadata": {"source": "architecture.md", "category": "architecture"},
    },
]


def _load_sample_dataset_text() -> str:
    if SAMPLE_DATASET_PATH.exists():
        return SAMPLE_DATASET_PATH.read_text(encoding="utf-8")
    return "[]"


def _get_rag_pipeline() -> RagPipeline:
    if "rag_pipeline" not in st.session_state:
        st.session_state["rag_pipeline"] = RagPipeline()
    pipeline: RagPipeline = st.session_state["rag_pipeline"]
    return pipeline


def _get_eval_engine() -> EvaluationEngine:
    if "eval_engine" not in st.session_state:
        st.session_state["eval_engine"] = EvaluationEngine()
    engine: EvaluationEngine = st.session_state["eval_engine"]
    return engine


def _run_async(coro: Any) -> Any:
    return asyncio.run(coro)


def _has_live_api_key() -> bool:
    return bool(settings.openai_api_key or settings.gemini_api_key or settings.anthropic_api_key)


def _render_overview(engine: EvaluationEngine, pipeline: RagPipeline) -> None:
    col1, col2, col3, col4 = st.columns(4)
    metrics_info = engine.describe_metrics()
    col1.metric("Platform Version", "1.0.0")
    col2.metric("Active Metrics", len(metrics_info))
    col3.metric("Indexed Chunks", pipeline.vector_store.count())
    col4.metric("Execution Mode", "Live Keys Detected" if _has_live_api_key() else "Offline Demo")

    st.subheader("Active Evaluation Metrics")
    st.dataframe(metrics_info, use_container_width=True, hide_index=True)

    st.subheader("Architecture Highlights")
    st.markdown(
        """
        - **M1 — Evaluation Dataset**: Strict Pydantic validation with isolated rejection tracking.
        - **M2 — RAG Pipeline**: Document parsing, chunking, deterministic embeddings, and search.
        - **M3 — Evaluation Engine**: Concurrent scoring for Faithfulness, Correctness, Relevance.
        - **FastAPI Backend**: REST API exposed under `/api/v1` with OpenAPI docs at `/docs`.
        """
    )


def _render_datasets() -> None:
    st.subheader("Evaluation Dataset Validator")
    st.caption(
        "Validate JSON arrays or JSONL records against AegisAI's `EvaluationCase` schema. "
        "Invalid records are isolated cleanly without halting valid ingestion."
    )

    col_left, col_right = st.columns([2, 1])
    with col_right:
        dataset_name = st.text_input("Dataset Name", value="sample_eval_cases")
        dataset_version = st.text_input("Dataset Version", value="v1")
        if st.button("Load Sample Dataset", use_container_width=True):
            st.session_state["dataset_json_input"] = _load_sample_dataset_text()

    with col_left:
        raw_json = st.text_area(
            "JSON / JSONL Content",
            value=st.session_state.get("dataset_json_input", _load_sample_dataset_text()),
            height=260,
        )

    if st.button("Validate Dataset", type="primary"):
        if not raw_json.strip():
            st.error("Please provide JSON or JSONL content before validating.")
            return

        result, dataset = DatasetLoader.load_from_json_string(
            json_content=raw_json,
            dataset_name=dataset_name.strip() or "custom_dataset",
            dataset_version=dataset_version.strip() or "v1",
        )

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Records", result.total_count)
        m2.metric("Valid Cases", result.valid_count)
        m3.metric("Rejected Cases", result.rejected_count)
        m4.metric("Dataset Status", "PASS" if result.is_fully_valid else "PARTIAL")

        if result.valid_cases:
            st.markdown(f"**Valid Cases (`{dataset.name}` · `{dataset.version}`)**")
            valid_rows = [
                {
                    "id": case.id,
                    "question": case.question,
                    "context_chunks": len(case.context),
                    "tags": ", ".join(case.tags),
                }
                for case in result.valid_cases
            ]
            st.dataframe(valid_rows, use_container_width=True, hide_index=True)

        if result.rejected_cases:
            st.warning("Rejected Cases (Isolated)")
            rejected_rows = [
                {
                    "index": rej.row_index,
                    "raw_id": rej.raw_data.get("id", "N/A")
                    if isinstance(rej.raw_data, dict)
                    else "N/A",
                    "errors": "; ".join(rej.error_reasons),
                }
                for rej in result.rejected_cases
            ]
            st.dataframe(rejected_rows, use_container_width=True, hide_index=True)


def _render_rag(pipeline: RagPipeline) -> None:
    st.subheader("RAG Pipeline Playground")
    st.caption(
        "Ingest documents into the in-memory vector store using offline deterministic embeddings "
        "and run grounded retrieval queries."
    )

    col_ingest, col_query = st.columns(2)

    with col_ingest:
        st.markdown("#### 1. Document Ingestion")
        if st.button("Load Sample Knowledge Base (4 Docs)", use_container_width=True):
            docs = [
                Document(id=d["id"], content=d["content"], metadata=d["metadata"])
                for d in SAMPLE_DOCS
            ]
            indexed = pipeline.ingest_documents(docs)
            st.success(f"Indexed {indexed} chunks. Total stored: {pipeline.vector_store.count()}.")

        doc_id = st.text_input("Document ID", value="custom-doc-001")
        doc_content = st.text_area(
            "Document Text",
            placeholder="Paste policy, FAQ, or technical documentation text here...",
            height=140,
        )
        if st.button("Ingest Custom Document", use_container_width=True):
            if not doc_content.strip():
                st.error("Document text cannot be empty.")
            else:
                indexed = pipeline.ingest_raw_text(text=doc_content, document_id=doc_id.strip())
                st.success(
                    f"Indexed {indexed} chunk(s) from `{doc_id}`. "
                    f"Total stored: {pipeline.vector_store.count()}."
                )

        st.metric("Total Indexed Chunks", pipeline.vector_store.count())

    with col_query:
        st.markdown("#### 2. Retrieve & Synthesize")
        question = st.text_input(
            "Question",
            value="What is the holiday return window?",
        )
        top_k = st.slider("Top-K Chunks", min_value=1, max_value=10, value=3)
        min_score = st.slider(
            "Min Similarity Score", min_value=0.0, max_value=1.0, value=0.0, step=0.05
        )

        if st.button("Run RAG Query", type="primary", use_container_width=True):
            if not question.strip():
                st.error("Please enter a question.")
            else:
                response = pipeline.query(
                    question=question,
                    top_k=top_k,
                    min_score=min_score,
                )
                st.info(f"**Answer:** {response.answer}")
                st.caption(
                    f"Latency: {response.metadata.get('latency_seconds', 0):.4f}s | "
                    f"Retrieved: {response.metadata.get('retrieved_count', 0)} chunk(s)"
                )
                for idx, item in enumerate(response.retrieved_documents, start=1):
                    with st.expander(
                        f"Chunk #{idx} — {item.chunk.document_id} (score: {item.score:.4f})"
                    ):
                        st.write(item.chunk.content)


def _render_evaluation(engine: EvaluationEngine) -> None:
    st.subheader("Evaluation Engine")
    st.caption(
        "Score AI responses concurrently across Faithfulness, Correctness, and Answer Relevance "
        "with configurable pass/fail thresholds."
    )

    with st.expander("Metric Thresholds", expanded=False):
        t_col1, t_col2, t_col3 = st.columns(3)
        faith_thresh = t_col1.slider("Faithfulness", 0.0, 1.0, 0.7, 0.05)
        corr_thresh = t_col2.slider("Correctness", 0.0, 1.0, 0.7, 0.05)
        rel_thresh = t_col3.slider("Answer Relevance", 0.0, 1.0, 0.7, 0.05)

    thresholds: dict[MetricType, float] = {
        MetricType.FAITHFULNESS: faith_thresh,
        MetricType.CORRECTNESS: corr_thresh,
        MetricType.ANSWER_RELEVANCE: rel_thresh,
    }

    mode = st.radio(
        "Evaluation Mode",
        options=["Single Case", "Batch (Sample Dataset)"],
        horizontal=True,
    )

    if mode == "Single Case":
        question = st.text_input(
            "Question",
            value="What is the return window for items purchased during the holiday sale?",
        )
        actual_answer = st.text_area(
            "Actual AI Answer",
            value=(
                "Items purchased between November 15 and December 31 during the holiday sale "
                "can be returned until January 31st of the following year."
            ),
            height=90,
        )
        expected_answer = st.text_area(
            "Expected Ground Truth Answer (Optional)",
            value=(
                "Items purchased during the holiday sale (Nov 15 - Dec 31) "
                "can be returned until January 31st of the following year."
            ),
            height=90,
        )
        context_raw = st.text_area(
            "Retrieved Context (one chunk per line)",
            value=(
                "Standard return policy allows returns within 30 days of delivery.\n"
                "Holiday Exception: Items purchased between November 15 and December 31 "
                "may be returned through January 31 of the following year."
            ),
            height=110,
        )

        if st.button("Evaluate Single Case", type="primary"):
            context_list = [line.strip() for line in context_raw.splitlines() if line.strip()]
            try:
                input_data = EvaluationInput(
                    question=question,
                    actual_answer=actual_answer,
                    expected_answer=expected_answer.strip() or None,
                    retrieved_context=context_list,
                    case_id="interactive-case-001",
                )
            except ValueError as exc:
                st.error(str(exc))
                return

            result: EvaluationResult = _run_async(
                engine.evaluate_case(input_data, thresholds=thresholds)
            )
            r1, r2, r3 = st.columns(3)
            r1.metric("Overall Result", "PASS" if result.passed else "FAIL")
            r2.metric("Composite Score", f"{result.composite_score:.4f}")
            r3.metric("Metrics Evaluated", len(result.metrics))

            metric_rows = [
                {
                    "metric": m.metric_type.value,
                    "score": m.score,
                    "threshold": m.threshold,
                    "status": "PASS" if m.passed else "FAIL",
                    "reason": m.reason,
                }
                for m in result.metrics
            ]
            st.dataframe(metric_rows, use_container_width=True, hide_index=True)
            st.bar_chart({m.metric_type.value: m.score for m in result.metrics})
    else:
        st.markdown(
            "Runs the Evaluation Engine across all bundled cases in "
            "`evaluation/datasets/v1/sample_eval_cases.json` using each case's expected answer "
            "or top retrieved context as the simulated response."
        )
        if st.button("Run Batch Evaluation", type="primary"):
            raw_cases = json.loads(_load_sample_dataset_text())
            inputs = [
                EvaluationInput(
                    question=c["question"],
                    actual_answer=c["expected_answer"],
                    expected_answer=c["expected_answer"],
                    retrieved_context=c.get("context", []),
                    case_id=c.get("id"),
                )
                for c in raw_cases
            ]
            results: list[EvaluationResult] = _run_async(
                engine.evaluate_batch(inputs, thresholds=thresholds)
            )
            passed = sum(1 for r in results if r.passed)
            total = len(results)
            pass_rate = (passed / total * 100.0) if total else 0.0

            b1, b2, b3, b4 = st.columns(4)
            b1.metric("Total Cases", total)
            b2.metric("Passed", passed)
            b3.metric("Failed", total - passed)
            b4.metric("Pass Rate", f"{pass_rate:.1f}%")

            summary_rows = [
                {
                    "case_id": r.case_id,
                    "composite_score": r.composite_score,
                    "status": "PASS" if r.passed else "FAIL",
                    **{m.metric_type.value: m.score for m in r.metrics},
                }
                for r in results
            ]
            st.dataframe(summary_rows, use_container_width=True, hide_index=True)
            st.bar_chart({r.case_id or "case": r.composite_score for r in results})


def main() -> None:
    st.set_page_config(
        page_title="AegisAI — AI Reliability & Evaluation Platform",
        page_icon="🛡️",
        layout="wide",
    )

    st.title("🛡️ AegisAI — AI Reliability & Evaluation Platform")
    st.caption(
        "Enterprise evaluation, RAG testing, and reliability diagnostics · "
        + ("Live API Keys Active" if _has_live_api_key() else "Offline Deterministic Demo Mode")
    )

    pipeline = _get_rag_pipeline()
    engine = _get_eval_engine()

    with st.sidebar:
        st.header("AegisAI Controls")
        st.write(f"**Environment:** `{settings.environment}`")
        st.write("**Version:** `1.0.0`")
        st.write(f"**Indexed Chunks:** `{pipeline.vector_store.count()}`")
        st.divider()
        st.markdown(
            "**API Endpoints**\n"
            "- `GET /health`\n"
            "- `POST /api/v1/datasets/validate`\n"
            "- `POST /api/v1/rag/ingest`\n"
            "- `POST /api/v1/rag/query`\n"
            "- `POST /api/v1/evaluate/case`\n"
            "- `POST /api/v1/evaluate/batch`"
        )
        st.divider()
        st.caption("No external API key required for offline deterministic workflows.")

    tab_overview, tab_datasets, tab_rag, tab_eval = st.tabs(
        ["Overview", "Dataset Validator", "RAG Playground", "Evaluation Engine"]
    )

    with tab_overview:
        _render_overview(engine, pipeline)
    with tab_datasets:
        _render_datasets()
    with tab_rag:
        _render_rag(pipeline)
    with tab_eval:
        _render_evaluation(engine)


if __name__ == "__main__":
    main()
