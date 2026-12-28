# 🧠 NL2SQL + RAG Analytics Assistant

An end-to-end **Natural Language to SQL (NL2SQL) + Retrieval-Augmented Generation (RAG)** analytics assistant built with **Python**, **DuckDB**, **Scikit-Learn TF-IDF RAG**, **SQL Safety Guardrails**, and **Streamlit**.

Designed for **AI Data Engineering** and **Self-Serve Business Intelligence**: users ask business questions in plain English, the RAG layer retrieves relevant table schemas and KPI formulas (`ROAS`, `CTR`, `CPA`), the NL2SQL engine generates DuckDB SQL, safety guardrails enforce read-only `SELECT` execution, and results render interactively.

---

## 🏗️ Architecture

```mermaid
flowchart LR
    U[User Question] --> R[RAG Retriever<br/>Schemas + KPI Glossary]
    R --> G[NL2SQL Generator<br/>OpenAI LLM or Offline Fallback]
    G --> V[SQL Safety Guardrails<br/>SELECT-only + LIMIT + No Injection]
    V --> D[(DuckDB Warehouse<br/>agencies · campaigns · daily_metrics)]
    D --> UI[Streamlit Analytics UI]
```

---

## ✨ Key Features
- **Schema & KPI Grounding (RAG):** Indexes table schemas and business KPI definitions (`ROAS`, `CTR`, `CPA`) so generated SQL uses accurate column names and formulas.
- **SQL Safety Guardrails:** Blocks destructive statements (`DROP`, `DELETE`, `UPDATE`, `INSERT`, `ALTER`, `ATTACH`), blocks multi-statement `;` injection, and enforces `LIMIT`.
- **Zero-Config Local Mode + LLM Mode:** Works 100% offline with deterministic analytical templates out of the box, or uses `OPENAI_API_KEY` when set.
- **Production Hygiene:** Automated `pytest` suite, `ruff` linting, `Dockerfile`, and GitHub Actions CI.

---

## 🚀 Quickstart

```bash
pip install -r requirements.txt
pytest -v
streamlit run app.py
```

### Optional: Enable OpenAI LLM Mode
```bash
export OPENAI_API_KEY="your-api-key"
streamlit run app.py
```

---

## 💬 Example Questions
- *"What is the ROAS by channel?"*
- *"Show total spend, revenue, and conversions by agency and region"*
- *"Which campaigns have the highest CTR and lowest CPA?"*
- *"Compare total revenue across all campaigns"*
