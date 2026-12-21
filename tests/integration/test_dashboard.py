"""Smoke tests for the Streamlit dashboard (app.py)."""

from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parents[2] / "app.py"


def test_dashboard_loads_without_errors() -> None:
    """Dashboard should initialize cleanly with all four tabs and no exceptions."""
    at = AppTest.from_file(str(APP_PATH), default_timeout=15)
    at.run()

    assert not at.exception, f"Dashboard raised an exception: {at.exception}"
    assert len(at.title) == 1
    assert "AegisAI" in at.title[0].value
    assert len(at.tabs) == 4


def test_dashboard_metrics_displayed() -> None:
    """Overview metrics should render platform version and active metric count."""
    at = AppTest.from_file(str(APP_PATH), default_timeout=15)
    at.run()

    assert not at.exception
    metric_labels = [m.label for m in at.metric]
    assert "Platform Version" in metric_labels
    assert "Active Metrics" in metric_labels
