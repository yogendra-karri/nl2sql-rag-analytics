"""Lightweight RAG retriever for database schemas, KPI definitions, and SQL examples."""

from __future__ import annotations

from dataclasses import dataclass

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


@dataclass(frozen=True)
class KnowledgeDoc:
    """Single document in the schema & business glossary knowledge base."""

    doc_id: str
    category: str
    content: str


DEFAULT_KNOWLEDGE_BASE: list[KnowledgeDoc] = [
    KnowledgeDoc(
        doc_id="schema_agencies",
        category="schema",
        content=(
            "Table agencies(agency_id INTEGER, agency_name VARCHAR, region VARCHAR, tier VARCHAR). "
            "Contains advertising agency metadata such as North America, EMEA, APAC regions and Enterprise or Growth tiers."
        ),
    ),
    KnowledgeDoc(
        doc_id="schema_campaigns",
        category="schema",
        content=(
            "Table campaigns(campaign_id INTEGER, agency_id INTEGER, campaign_name VARCHAR, channel VARCHAR, status VARCHAR). "
            "Joins to agencies on agency_id. Channels include YouTube, Search, Display, Shopping."
        ),
    ),
    KnowledgeDoc(
        doc_id="schema_daily_metrics",
        category="schema",
        content=(
            "Table daily_metrics(metric_date DATE, campaign_id INTEGER, impressions INTEGER, clicks INTEGER, "
            "conversions INTEGER, spend_usd DOUBLE, revenue_usd DOUBLE). Joins to campaigns on campaign_id."
        ),
    ),
    KnowledgeDoc(
        doc_id="kpi_roas",
        category="kpi",
        content=(
            "ROAS (Return on Ad Spend) = SUM(revenue_usd) / NULLIF(SUM(spend_usd), 0). "
            "Measures revenue generated per dollar spent on advertising."
        ),
    ),
    KnowledgeDoc(
        doc_id="kpi_ctr_cpa",
        category="kpi",
        content=(
            "CTR (Click-Through Rate) = SUM(clicks) * 100.0 / NULLIF(SUM(impressions), 0). "
            "CPA (Cost Per Acquisition) = SUM(spend_usd) / NULLIF(SUM(conversions), 0)."
        ),
    ),
]


class SchemaRAGRetriever:
    """TF-IDF cosine-similarity retriever for schema and KPI grounding."""

    def __init__(self, docs: list[KnowledgeDoc] | None = None) -> None:
        self.docs = docs or DEFAULT_KNOWLEDGE_BASE
        self._vectorizer = TfidfVectorizer(stop_words="english")
        self._matrix = self._vectorizer.fit_transform([d.content for d in self.docs])

    def retrieve(self, query: str, top_k: int = 3) -> list[KnowledgeDoc]:
        """Return top-k most relevant schema/KPI documents for a user question."""
        if not query.strip():
            return self.docs[:top_k]
        query_vec = self._vectorizer.transform([query])
        scores = cosine_similarity(query_vec, self._matrix).flatten()
        ranked_indices = scores.argsort()[::-1][:top_k]
        return [self.docs[int(idx)] for idx in ranked_indices]
