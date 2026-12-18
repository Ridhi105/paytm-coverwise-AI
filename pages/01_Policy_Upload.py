import streamlit as st

from modules.clause_segmenter import segment_pages
from modules.hybrid_retriever import HybridRetriever
from modules.pdf_reader import extract_pages_from_bytes
from modules.policy_health import analyze_policy_health
from modules.ui import (
    apply_coverwise_style,
    reset_policy_chat_history,
    section_header,
)


st.set_page_config(page_title="Upload Policy | CoverWise", page_icon="📄", layout="wide")
apply_coverwise_style()
section_header(
    "POLICY DOCUMENT",
    "Upload and analyze a health policy",
    "Extract text, build a page-aware search index, and detect policy topics.",
)

uploaded_file = st.file_uploader(
    "Choose a health insurance PDF",
    type=["pdf"],
    help="The PDF is processed in memory for this session.",
)

if st.button("Analyze uploaded policy", width="stretch"):
    if uploaded_file is None:
        st.error("Upload a PDF before starting analysis.")
    else:
        try:
            pdf_bytes = uploaded_file.getvalue()
            pages = extract_pages_from_bytes(pdf_bytes)
            chunks = segment_pages(pages)
            retriever = HybridRetriever(top_k=5)
            chunk_count = retriever.index_documents(chunks)
            analysis = analyze_policy_health(chunks)

            reset_policy_chat_history(st.session_state, pdf_bytes)
            st.session_state["policy_pages"] = pages
            st.session_state["policy_chunks"] = chunks
            st.session_state["policy_retriever"] = retriever
            st.session_state["policy_analysis"] = analysis
            st.session_state["policy_name"] = uploaded_file.name

            st.success(f"Analyzed {uploaded_file.name}")
            metric_columns = st.columns(3)
            metric_columns[0].metric("PDF pages", len(pages))
            metric_columns[1].metric("Policy chunks", chunk_count)
            metric_columns[2].metric(
                "Topics detected",
                sum(1 for item in analysis.values() if item["detected"]),
            )

            detected = [
                name.replace("_", " ").title()
                for name, item in analysis.items()
                if item["detected"]
            ]
            st.write("**Detected topics:** " + ", ".join(detected))

            extracted_text = "\n\n".join(
                f"[Page {page['page_number']}]\n{page['text']}"
                for page in pages
            )
            st.download_button(
                "Download extracted text",
                data=extracted_text,
                file_name=f"{uploaded_file.name.rsplit('.', 1)[0]}_text.txt",
                mime="text/plain",
            )
        except (ValueError, RuntimeError, OSError) as error:
            st.error(str(error))

if "policy_name" in st.session_state:
    st.info(
        f"Current policy: {st.session_state['policy_name']} "
        f"({len(st.session_state.get('policy_pages', []))} pages)"
    )

st.markdown(
    '<div class="coverwise-note"><strong>Accuracy note</strong><br>'
    'CoverWise only reports topics found in the uploaded PDF. '
    'A topic not detected here should be verified in the complete policy.</div>',
    unsafe_allow_html=True,
)