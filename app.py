"""Interactive Streamlit UI for the NL2SQL + RAG Analytics Assistant."""

import streamlit as st

from src.pipeline import NL2SQLRAGPipeline

st.set_page_config(page_title="NL2SQL + RAG Analytics Assistant", page_icon="🧠", layout="wide")

st.title("🧠 NL2SQL + RAG Analytics Assistant")
st.caption("Ask business questions in plain English — grounded in schema & KPI RAG, guarded by read-only SQL validation, executed on DuckDB.")

if "pipeline" not in st.session_state:
    st.session_state.pipeline = NL2SQLRAGPipeline()

sample_questions = [
    "What is the ROAS by channel?",
    "Show total spend, revenue, and conversions by agency and region",
    "Which campaigns have the highest CTR and lowest CPA?",
    "Compare total revenue across all campaigns",
]

with st.sidebar:
    st.subheader("Sample Questions")
    selected = st.radio("Try an example:", sample_questions, index=0)

question = st.text_input("Ask an analytical question:", value=selected)

if st.button("Run Query", type="primary") or question:
    result, df = st.session_state.pipeline.ask(question)

    col1, col2 = st.columns([1, 1])
    with col1:
        st.subheader("Generated & Validated SQL")
        st.code(result.sql, language="sql")
        st.caption(f"Returned {result.row_count} rows in {result.execution_ms} ms")

    with col2:
        st.subheader("Retrieved RAG Context")
        for ctx in result.retrieved_context:
            st.info(ctx)

    st.subheader("Query Results")
    st.dataframe(df, use_container_width=True)
