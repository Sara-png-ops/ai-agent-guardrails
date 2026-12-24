"""Streamlit interface. Run: streamlit run app.py"""
import json
import os

import streamlit as st

from agent import research, send_email
from guardrails import Guard
from report import markdown, pdf

st.set_page_config(page_title="Business Research Agent", page_icon="🔎")
st.title("Business Research Agent")
st.caption("Cited one-page briefs from public sources.")

missing = [k for k in ("ANTHROPIC_API_KEY", "TAVILY_API_KEY") if not os.getenv(k)]
if missing:
    st.error("Set these environment variables, then restart: " + ", ".join(missing))
    st.stop()

with st.form("research"):
    company = st.text_input("Company name", help="Add a country or industry if the name is common.")
    run = st.form_submit_button("Research", type="primary")

if run:
    st.session_state.pop("result", None)
    try:
        st.session_state.pop("pending", None)
        guard = st.session_state.guard = Guard()
        with st.status("Starting research...") as status:
            st.session_state.result = research(company, lambda m: status.update(label=m + "..."), guard)
            status.update(label="Research complete", state="complete")
    except Exception as e:  # show API and network failures in the UI
        st.error(f"Research failed: {e}")

if result := st.session_state.get("result"):
    name = "".join(c for c in result["company"] if c.isalnum()) or "company"
    left, right = st.columns(2)
    left.download_button("Download as PDF", pdf(result), f"{name}_brief.pdf", "application/pdf")
    right.download_button("Download JSON", json.dumps(result, indent=2), f"{name}.json",
                          "application/json")
    st.markdown(markdown(result))

    guard = st.session_state.guard
    st.subheader("Email this brief (simulated)")
    to = st.text_input("Recipient")
    try:
        if st.button("Request approval", disabled=not to):
            st.session_state.pending = guard.propose(
                "send_email", send_email, to=to,
                subject=f"Research brief: {result['company']}", body=markdown(result))
        action = st.session_state.get("pending")
        if action and action.status == "pending":
            st.warning("PENDING APPROVAL: send_email")
            st.json(action.args)
            yes, no = st.columns(2)
            if yes.button("Approve"):
                st.success(guard.decide(action, True))
            elif no.button("Reject"):
                guard.decide(action, False)
                st.info("Rejected. Nothing was sent.")
    except Exception as e:
        st.error(str(e))
    st.caption(guard.summary())
