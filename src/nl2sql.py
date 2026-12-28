"""NL2SQL generator with read-only SQL safety guardrails."""

from __future__ import annotations

import os
import re

from src.rag import KnowledgeDoc

FORBIDDEN_KEYWORDS = (
    "DROP",
    "DELETE",
    "UPDATE",
    "INSERT",
    "ALTER",
    "TRUNCATE",
    "CREATE",
    "REPLACE",
    "ATTACH",
    "DETACH",
    "COPY",
)


class UnsafeSQLError(ValueError):
    """Raised when generated SQL violates read-only safety guardrails."""


def validate_sql(sql: str, default_limit: int = 100) -> str:
    """Ensure SQL is a single read-only SELECT/WITH statement and enforce a row limit."""
    cleaned = sql.strip().rstrip(";").strip()
    if not cleaned:
        raise UnsafeSQLError("Generated SQL query is empty.")

    if ";" in cleaned:
        raise UnsafeSQLError("Multiple SQL statements are not allowed.")

    upper_sql = cleaned.upper()
    if not upper_sql.startswith(("SELECT", "WITH")):
        raise UnsafeSQLError("Only read-only SELECT/WITH queries are permitted.")

    for keyword in FORBIDDEN_KEYWORDS:
        if re.search(rf"\b{keyword}\b", upper_sql):
            raise UnsafeSQLError(f"Forbidden SQL keyword detected: {keyword}")

    if not re.search(r"\bLIMIT\b", upper_sql):
        cleaned = f"{cleaned}\nLIMIT {default_limit}"

    return cleaned


def generate_sql(question: str, context_docs: list[KnowledgeDoc]) -> str:
    """Generate SQL from a natural-language question grounded in RAG context."""
    if os.getenv("OPENAI_API_KEY"):
        llm_sql = _try_openai_nl2sql(question, context_docs)
        if llm_sql:
            return llm_sql

    return _deterministic_nl2sql(question)


def _try_openai_nl2sql(question: str, context_docs: list[KnowledgeDoc]) -> str | None:
    """Optional OpenAI NL2SQL call when OPENAI_API_KEY is provided."""
    try:
        import json
        import urllib.request

        context_text = "\n".join(f"- [{d.category}] {d.content}" for d in context_docs)
        prompt = (
            "You are a senior analytics engineer. Convert the question to a single DuckDB SELECT query.\n"
            "Return ONLY raw SQL with no markdown fences.\n\n"
            f"Context:\n{context_text}\n\nQuestion: {question}"
        )
        payload = json.dumps(
            {
                "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0,
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            "https://api.openai.com/v1/chat/completions",
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}",
            },
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        raw = data["choices"][0]["message"]["content"].strip()
        return raw.removeprefix("```sql").removeprefix("```").removesuffix("```").strip()
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        return None


def _deterministic_nl2sql(question: str) -> str:
    """Offline analytical SQL templates for common AdTech/BI questions."""
    q = question.lower()

    if "roas" in q or "return on ad spend" in q:
        return """
        SELECT
            c.channel,
            ROUND(SUM(m.spend_usd), 2) AS total_spend_usd,
            ROUND(SUM(m.revenue_usd), 2) AS total_revenue_usd,
            ROUND(SUM(m.revenue_usd) / NULLIF(SUM(m.spend_usd), 0), 2) AS roas
        FROM daily_metrics m
        JOIN campaigns c ON m.campaign_id = c.campaign_id
        GROUP BY c.channel
        ORDER BY roas DESC
        """.strip()

    if "agency" in q or "agencies" in q or "region" in q:
        return """
        SELECT
            a.agency_name,
            a.region,
            a.tier,
            ROUND(SUM(m.spend_usd), 2) AS total_spend_usd,
            ROUND(SUM(m.revenue_usd), 2) AS total_revenue_usd,
            SUM(m.conversions) AS total_conversions
        FROM daily_metrics m
        JOIN campaigns c ON m.campaign_id = c.campaign_id
        JOIN agencies a ON c.agency_id = a.agency_id
        GROUP BY a.agency_name, a.region, a.tier
        ORDER BY total_revenue_usd DESC
        """.strip()

    if "ctr" in q or "click" in q or "cpa" in q:
        return """
        SELECT
            c.campaign_name,
            c.channel,
            SUM(m.impressions) AS impressions,
            SUM(m.clicks) AS clicks,
            ROUND(SUM(m.clicks) * 100.0 / NULLIF(SUM(m.impressions), 0), 2) AS ctr_pct,
            ROUND(SUM(m.spend_usd) / NULLIF(SUM(m.conversions), 0), 2) AS cpa_usd
        FROM daily_metrics m
        JOIN campaigns c ON m.campaign_id = c.campaign_id
        GROUP BY c.campaign_name, c.channel
        ORDER BY ctr_pct DESC
        """.strip()

    return """
    SELECT
        c.campaign_name,
        c.channel,
        c.status,
        ROUND(SUM(m.spend_usd), 2) AS total_spend_usd,
        ROUND(SUM(m.revenue_usd), 2) AS total_revenue_usd,
        SUM(m.conversions) AS total_conversions
    FROM daily_metrics m
    JOIN campaigns c ON m.campaign_id = c.campaign_id
    GROUP BY c.campaign_name, c.channel, c.status
    ORDER BY total_revenue_usd DESC
    """.strip()
