"""Unit and integration tests for the NL2SQL + RAG pipeline."""

import pytest

from src.nl2sql import UnsafeSQLError, validate_sql
from src.pipeline import NL2SQLRAGPipeline
from src.rag import SchemaRAGRetriever


def test_rag_retrieves_roas_definition() -> None:
    retriever = SchemaRAGRetriever()
    docs = retriever.retrieve("What is the ROAS by channel?", top_k=2)
    doc_ids = {d.doc_id for d in docs}
    assert "kpi_roas" in doc_ids


def test_sql_guardrails_block_destructive_queries() -> None:
    with pytest.raises(UnsafeSQLError):
        validate_sql("DROP TABLE daily_metrics")

    with pytest.raises(UnsafeSQLError):
        validate_sql("DELETE FROM agencies WHERE agency_id = 1")

    with pytest.raises(UnsafeSQLError):
        validate_sql("SELECT * FROM agencies; DROP TABLE campaigns")


def test_sql_guardrails_enforce_limit() -> None:
    safe = validate_sql("SELECT * FROM agencies", default_limit=50)
    assert safe.endswith("LIMIT 50")


def test_pipeline_roas_end_to_end() -> None:
    pipeline = NL2SQLRAGPipeline()
    result, df = pipeline.ask("What is the ROAS by channel?")
    assert result.row_count > 0
    assert "roas" in df.columns
    assert "YouTube" in df["channel"].values


def test_pipeline_agency_region_end_to_end() -> None:
    pipeline = NL2SQLRAGPipeline()
    result, df = pipeline.ask("Show revenue and conversions by agency and region")
    assert result.row_count == 4
    assert {"agency_name", "region", "total_revenue_usd"}.issubset(df.columns)
