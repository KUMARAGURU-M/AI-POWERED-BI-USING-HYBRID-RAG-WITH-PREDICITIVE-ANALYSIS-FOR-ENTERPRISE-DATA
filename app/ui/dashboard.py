import streamlit as st

from app.agent.planner import create_agent_plan
from app.agent.executor import execute_plan
from app.utils.database import get_db_schema, init_database
from app.utils.charts import create_chart


def main():
    st.set_page_config(
        page_title="Conversational BI – Hybrid RAG",
        layout="wide"
    )

    # ---------- HEADER ----------
    st.title("Conversational BI using Hybrid RAG + ML Forecasting")
    st.markdown(
        "Ask business questions in natural language. "
        "The AI retrieves historical data, analyzes reports, "
        "and predicts future demand using Machine Learning."
    )

    # ---------- SIDEBAR ----------
    with st.sidebar:
        st.header("System Info")
        st.success("Connected to business transaction database")

        st.markdown("---")
        st.subheader("About")
        st.markdown(
            """
            **Architecture**
            - Planner Agent (LLM)
            - SQL Retriever (Structured Data)
            - Vector Retriever (Unstructured Data)
            - ML Predictor (Demand Forecasting)
            - Fusion Agent (Final Answer + Reasoning)

            **Use-cases**
            - Conversational Business Intelligence
            - Predictive Sales Forecasting
            """
        )


    # ---------- USER INPUT ----------
    query = st.text_input(
        "Ask a business question:",
        placeholder="e.g., Predict demand for Webcam Pro next quarter"
    )

    if st.button("Get Answer", type="primary"):
        if not query.strip():
            st.warning("Please enter a question.")
            return

        with st.spinner("Analyzing, retrieving data, and generating insights..."):
            schema = get_db_schema()
            plan = create_agent_plan(query, schema)
            results = execute_plan(query, plan)

        # ---------- OUTPUT ----------
        st.markdown("---")

        col1, col2 = st.columns([2, 3])

        # ----- SUMMARY -----
        with col1:
            st.subheader("💡 Synthesized Answer")
            st.success(results.get("final_summary", "No answer generated."))

            # ----- ML PREDICTION (NEW) -----
            ml_pred = results.get("ml_prediction")
            if ml_pred and "predicted_demand" in ml_pred:
                st.subheader("📈 Predicted Demand")
                st.metric(
                    label=f"{ml_pred['product']} (Q{ml_pred['quarter']})",
                    value=f"{ml_pred['predicted_demand']} units"
                )

        # ----- CHART -----
        with col2:
            st.subheader("📊 Visualization")
            chart_json = results.get("chart_json")
            if chart_json:
                fig = create_chart(chart_json)
                if fig:
                    st.pyplot(fig)
                else:
                    st.info("Chart data was not suitable for visualization.")
            else:
                st.info("No chart generated for this question.")

        # ---------- XAI / TRANSPARENCY ----------
        with st.expander("🔍 Show Technical Details (Explainable AI)"):

            st.subheader("🧠 Reasoning")
            st.info(results.get("reasoning", "No reasoning available."))

            # ----- ML DETAILS -----
            if ml_pred:
                st.subheader("🤖 ML Prediction Details")
                st.json(ml_pred)

            st.subheader("📄 Retrieved Documents")
            for item in results.get("raw_vector_results", []):
                st.code(item["query"], language="text")
                for doc in item["data"]:
                    st.markdown(f"- {doc}")

            st.subheader("🔢 SQL Query Results")
            for item in results.get("raw_sql_results", []):
                st.code(item["query"], language="sql")
                st.dataframe(item["data"])


if __name__ == "__main__":
    main()
