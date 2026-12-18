import pandas as pd
import streamlit as st

from modules.clause_segmenter import segment_pages
from modules.pdf_reader import extract_pages_from_bytes
from modules.policy_comparison import compare_policy_health
from modules.policy_health import analyze_policy_health
from modules.ui import apply_coverwise_style, section_header


st.set_page_config(page_title="Compare Policies | CoverWise", page_icon="⚖️", layout="wide")
apply_coverwise_style()
section_header(
    "POLICY COMPARISON",
    "Compare detected policy topics",
    "The comparison only reports evidence found in each uploaded policy.",
)

first_file = st.file_uploader("First policy PDF", type=["pdf"], key="first_policy")
second_file = st.file_uploader("Second policy PDF", type=["pdf"], key="second_policy")

if st.button("Compare policies", width="stretch"):
    if first_file is None or second_file is None:
        st.error("Upload both policy PDFs to compare.")
    else:
        try:
            first_pages = extract_pages_from_bytes(first_file.getvalue())
            second_pages = extract_pages_from_bytes(second_file.getvalue())
            first_analysis = analyze_policy_health(segment_pages(first_pages))
            second_analysis = analyze_policy_health(segment_pages(second_pages))
            comparison = compare_policy_health(first_analysis, second_analysis)

            st.success("Comparison complete")
            table = pd.DataFrame(comparison)
            table["category"] = table["category"].str.replace("_", " ").str.title()
            st.dataframe(table, width="stretch", hide_index=True)
            st.download_button(
                "Download comparison CSV",
                data=table.to_csv(index=False),
                file_name="coverwise_policy_comparison.csv",
                mime="text/csv",
            )
        except (ValueError, RuntimeError, OSError) as error:
            st.error(str(error))