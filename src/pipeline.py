"""End-to-end NL2SQL + RAG analytics pipeline."""

from __future__ import annotations

import time

import duckdb
import pandas as pd
from pydantic import BaseModel

from src.db import get_connection
from src.nl2sql import generate_sql, validate_sql
from src.rag import KnowledgeDoc, SchemaRAGRetriever


class QueryResult(BaseModel):
    """Structured result from an NL2SQL + RAG execution."""

    question: str
    sql: str
    retrieved_context: list[str]
    row_count: int
    execution_ms: float
    rows: list[dict]


class NL2SQLRAGPipeline:
    """Coordinates RAG retrieval, SQL generation, safety validation, and DuckDB execution."""

    def __init__(
        self,
        conn: duckdb.DuckDBPyConnection | None = None,
        retriever: SchemaRAGRetriever | None = None,
    ) -> None:
        self.conn = conn or get_connection(":memory:")
        self.retriever = retriever or SchemaRAGRetriever()

    def ask(self, question: str, top_k: int = 3) -> tuple[QueryResult, pd.DataFrame]:
        """Run the full NL2SQL + RAG pipeline for a natural-language question."""
        start = time.perf_counter()
        docs: list[KnowledgeDoc] = self.retriever.retrieve(question, top_k=top_k)
        raw_sql = generate_sql(question, docs)
        safe_sql = validate_sql(raw_sql)
        df = self.conn.execute(safe_sql).df()
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)

        result = QueryResult(
            question=question,
            sql=safe_sql,
            retrieved_context=[f"[{d.category}] {d.content}" for d in docs],
            row_count=len(df),
            execution_ms=elapsed_ms,
            rows=df.to_dict(orient="records"),
        )
        return result, df
