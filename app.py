"""Run with: python -m streamlit run app.py"""
import csv
import hashlib
import io
import os

import streamlit as st
from dotenv import load_dotenv

from extraction import SAMPLE, extract_with_ai, read_pdf, review_rows, sample_result

load_dotenv()
st.set_page_config(page_title="SupplAi", page_icon="🌱", layout="centered")


def clear_session():
    st.session_state.clear()


st.title("SupplAi")
st.write("Prepare ESG figures from a document, check the sources and download your answers.")
st.caption("Student prototype • Check every figure before sharing it with a buyer.")
st.button("Clear this session", on_click=clear_session)
mode = st.radio("Choose a document", ["Fictional sample", "Upload a PDF"], horizontal=True)
uploaded = None
if mode == "Upload a PDF":
    uploaded = st.file_uploader("Upload a text-based PDF (up to 10 MB, 30 pages)", type=["pdf"])
    if uploaded is None:
        st.stop()
    document_bytes = uploaded.getvalue()
    document_id = hashlib.sha256(document_bytes).hexdigest()
else:
    document_id = "fictional-sample"

if st.session_state.get("document_id") != document_id:
    
    st.session_state.clear()
    st.session_state.document_id = document_id
    try:
        st.session_state.review_text = SAMPLE if uploaded is None else read_pdf(document_bytes)
    except ValueError as error:
        st.error(str(error))
        st.stop()
if "review_text" not in st.session_state:
    st.error("Please choose another document or clear this session and try again.")
    st.stop()

st.subheader("Review the text")
st.write("Remove private details here. Keep the page markers so source references work.")
text = st.text_area("Text available for processing", key="review_text", height=260)
field_text = st.text_area(
    "Figures to extract (one per line)",
    value="Reporting period\nElectricity consumption",
)
fields = list(dict.fromkeys(line.strip() for line in field_text.splitlines() if line.strip()))
method = st.radio("Processing method", ["Sample walkthrough (no AI request)", "AI extraction"])
model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
signature = hashlib.sha256((text + repr(fields) + method + model).encode()).hexdigest()
approval = st.checkbox(
    "I reviewed this text and approve sending it to OpenAI for extraction."
    if method == "AI extraction" else "I reviewed this fictional sample.",
    key="approval_" + signature,
)
if method == "AI extraction":
    st.caption(
        "Only the text shown above and the requested field names are sent to OpenAI. "
        "The app keeps documents in session memory and does not intentionally save them to disk. "
        "Provider retention rules still apply. Use fictional or already-redacted documents for testing."
    )

if st.button("Extract figures", type="primary", disabled=not approval):
    st.session_state.pop("rows", None)
    try:
        if not text.strip() or len(text) > 60000:
            raise ValueError("Provide between 1 and 60,000 characters of text.")
        if not 1 <= len(fields) <= 12 or any(len(field) > 150 for field in fields):
            raise ValueError("Request 1–12 fields, each under 150 characters.")
        if method == "Sample walkthrough (no AI request)":
            if text != SAMPLE or fields != ["Reporting period", "Electricity consumption"]:
                raise ValueError("The walkthrough uses the unchanged fictional sample and default fields. Choose AI extraction for your own text.")
            result = sample_result()
        else:
            api_key = os.getenv("OPENAI_API_KEY", "")
            if not api_key:
                raise ValueError("Add OPENAI_API_KEY to your .env file, then restart the app.")
            with st.spinner("Extracting figures…"):
                result = extract_with_ai(text, fields, api_key, model)
        st.session_state.rows = review_rows(result, fields, text)
        st.session_state.result_signature = signature
        st.session_state.result_version = st.session_state.get("result_version", 0) + 1
    except ValueError as error:
        st.error(str(error))
    except Exception:
        st.error("The AI request failed. Check your key, API credit, model access and connection. No report was generated.")

if st.session_state.get("result_signature") == signature and "rows" in st.session_state:
    st.subheader("Check your answers")
    st.write("Edit any incorrect values. A source match only checks text presence, so review its meaning too.")
    version = str(st.session_state.result_version)
    edited = st.data_editor(
        st.session_state.rows,
        disabled=["Field", "Check"],
        hide_index=True,
        key="results_" + version,
    )
    review_signature = hashlib.sha256(repr(edited).encode()).hexdigest()
    confirmed = st.checkbox("I checked these answers against the source.", key="confirmed_" + version + review_signature)
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=list(edited[0]))
    writer.writeheader()
    for row in edited:
        safe_row = {key: ("'" + str(value) if str(value).lstrip().startswith(("=", "+", "-", "@")) else value) for key, value in row.items()}
        safe_row["Check"] = "User reviewed"
        writer.writerow(safe_row)
    st.download_button("Download reviewed CSV", output.getvalue().encode("utf-8-sig"),
                       file_name="supplai_figures.csv", mime="text/csv", disabled=not confirmed)
