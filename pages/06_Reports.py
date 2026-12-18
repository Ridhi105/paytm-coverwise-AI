import streamlit as st

from modules.report_generator import generate_csv_report
from modules.ui import apply_coverwise_style, section_header


st.set_page_config(page_title="Reports | CoverWise", page_icon="📊", layout="wide")
apply_coverwise_style()
section_header(
    "REPORTS",
    "Download your CoverWise analysis",
    "Combine family protection and policy-analysis findings into a CSV report.",
)

family_result = st.session_state.get("family_result")
policy_analysis = st.session_state.get("policy_analysis")

if family_result is None and policy_analysis is None:
    st.info("Complete a family analysis or upload a policy to generate a report.")
else:
    csv_report = generate_csv_report(
        family_result=family_result,
        policy_analysis=policy_analysis,
    )
    st.success("Report ready")
    st.download_button(
        "Download CoverWise report (CSV)",
        data=csv_report,
        file_name="coverwise_report.csv",
        mime="text/csv",
    )

    st.subheader("Report preview")
    import pandas as pd
    from io import StringIO

    st.dataframe(
        pd.read_csv(StringIO(csv_report)),
        width="stretch",
        hide_index=True,
    )