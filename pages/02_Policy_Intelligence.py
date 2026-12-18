import streamlit as st

from modules.ui import apply_coverwise_style, section_header


st.set_page_config(page_title="Policy Intelligence | CoverWise", page_icon="🔎", layout="wide")
apply_coverwise_style()
section_header(
    "POLICY INTELLIGENCE",
    "Evidence from your policy",
    "Review detected topics and the exact source text with page references.",
)

analysis = st.session_state.get("policy_analysis")
chunks = st.session_state.get("policy_chunks", [])

if not analysis:
    st.info("Upload a policy first to inspect its clauses.")
    if st.button("Go to policy upload"):
        st.switch_page("pages/01_Policy_Upload.py")
else:
    category_names = list(analysis.keys())
    tabs = st.tabs([
        name.replace("_", " ").title()
        for name in category_names
    ])

    for tab, category in zip(tabs, category_names):
        finding = analysis[category]
        with tab:
            if not finding["detected"]:
                st.warning(
                    "No wording matching this topic was detected in the uploaded PDF."
                )
                continue

            st.success(
                f"{len(finding['evidence'])} supporting clause"
                f"{'s' if len(finding['evidence']) != 1 else ''} found."
            )
            for evidence in finding["evidence"]:
                pages = evidence.get("page_numbers", [])
                page_reference = (
                    ", ".join(str(page) for page in pages)
                    if pages
                    else str(evidence.get("page_number", "Unknown"))
                )
                with st.expander(
                    f"{evidence['heading']} · Page {page_reference}",
                    expanded=False,
                ):
                    st.write(evidence["text"])

    st.caption(
        f"Source document: {st.session_state.get('policy_name', 'Uploaded policy')} "
        f"· {len(chunks)} searchable chunks"
    )