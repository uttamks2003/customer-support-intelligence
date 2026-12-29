import os

import httpx
import pandas as pd
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
TIMEOUT = 90.0  # triage can be slow on a cold model; the API has its own 20 s limit

st.set_page_config(page_title="Customer Support Intelligence", layout="wide")
st.title("Customer Support Intelligence")
st.caption("Synthetic data. The API must be running at " + API_URL)


def api_get(path: str, **params):
    response = httpx.get(f"{API_URL}{path}", params=params, timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


def api_post(path: str, body: dict):
    response = httpx.post(f"{API_URL}{path}", json=body, timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


tab_tickets, tab_triage, tab_ask = st.tabs(["Tickets", "Triage", "Help articles"])

with tab_tickets:
    st.subheader("Tickets")
    col1, col2, col3 = st.columns(3)
    status = col1.selectbox("Status", ["any", "open", "pending", "closed"])
    category = col2.selectbox(
        "Category", ["any", "billing", "account", "shipping", "product", "technical", "promotions"]
    )
    priority = col3.selectbox("Priority", ["any", "low", "medium", "high"])

    filters = {}
    if status != "any":
        filters["status"] = status
    if category != "any":
        filters["category"] = category
    if priority != "any":
        filters["priority"] = priority

    try:
        tickets = api_get("/tickets", **filters)
        st.dataframe(pd.DataFrame(tickets), use_container_width=True)
        st.caption(f"{len(tickets)} tickets")
    except httpx.HTTPError as exc:
        st.error(f"Could not load tickets: {exc}")

with tab_triage:
    st.subheader("Triage a ticket")
    text = st.text_area("Ticket text", placeholder="Paste a customer message here")
    if st.button("Triage", disabled=not text.strip()):
        with st.spinner("Asking the model..."):
            try:
                result = api_post("/triage", {"text": text})
            except httpx.HTTPError as exc:
                st.error(f"Triage failed: {exc}")
            else:
                if result["source"] == "fallback":
                    st.warning("The language model did not answer in time, so the fallback was used.")
                else:
                    st.success("Answered by the language model.")
                st.json(result)

with tab_ask:
    st.subheader("Ask the help articles")
    question = st.text_input("Question", placeholder="e.g. how long do refunds take?")
    if st.button("Ask", disabled=not question.strip()):
        with st.spinner("Searching the articles..."):
            try:
                result = api_post("/ask", {"question": question})
            except httpx.HTTPError as exc:
                st.error(f"Question failed: {exc}")
            else:
                if result["found"]:
                    st.write(result["answer"])
                    st.caption("Sources: " + ", ".join(result["sources"]))
                else:
                    st.info("The help articles do not cover this question.")