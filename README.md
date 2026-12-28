# NL2SQL + RAG Analytics Assistant

A lightweight natural-language-to-SQL app built on DuckDB, TF-IDF schema/KPI retrieval, and Streamlit.

I built this to solve a common analytics bottleneck: business users know what metric they want (`ROAS`, `CTR`, `CPA`), but not which tables to join or how those metrics are defined in SQL. Instead of letting an LLM guess table names, this pipeline retrieves the relevant schema and KPI formulas first, generates DuckDB SQL, runs read-only safety checks, and executes the query.

## How it works

```mermaid
flowchart LR
    U[Question] --> R[Schema & KPI Retriever]
    R --> G[SQL Generator]
    G --> V[Read-Only Validator]
    V --> D[(DuckDB)]
    D --> UI[Streamlit UI]
```

1. **Schema & KPI grounding (`src/rag.py`):** Indexes table schemas (`agencies`, `campaigns`, `daily_metrics`) and KPI formulas (`ROAS`, `CTR`, `CPA`) using TF-IDF cosine similarity.
2. **SQL generation (`src/nl2sql.py`):** Uses `OPENAI_API_KEY` when set, and falls back to local query templates so the app and test suite run offline without API keys.
3. **Read-only guardrails (`validate_sql`):** Rejects non-`SELECT` statements, blocks keywords like `DROP`/`DELETE`/`UPDATE`/`INSERT`/`ATTACH`, blocks multi-statement `;` queries, and adds a default `LIMIT`.
4. **Execution & UI (`src/pipeline.py`, `app.py`):** Runs the validated query against DuckDB and displays the SQL, retrieved context, and results table in Streamlit.

## Run locally

```bash
pip install -r requirements.txt
python -m pytest -v
streamlit run app.py
```

If you want to test with OpenAI instead of the offline fallback:

```bash
export OPENAI_API_KEY="your-api-key"
streamlit run app.py
```

## Example questions

- `What is the ROAS by channel?`
- `Show total spend, revenue, and conversions by agency and region`
- `Which campaigns have the highest CTR and lowest CPA?`
- `Compare total revenue across all campaigns`

## Repo layout

```text
nl2sql-rag-analytics/
├── .github/workflows/ci.yml   # ruff + pytest on push/PR
├── src/
│   ├── db.py                  # DuckDB setup and sample AdTech data
│   ├── rag.py                 # TF-IDF schema and KPI retriever
│   ├── nl2sql.py              # SQL generation and read-only validation
│   └── pipeline.py            # Query execution pipeline
├── tests/
│   └── test_nl2sql_rag.py
├── app.py                     # Streamlit app
├── Dockerfile
└── requirements.txt
```
