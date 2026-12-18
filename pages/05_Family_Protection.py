import plotly.graph_objects as go
import streamlit as st

from modules.protection_gap import calculate_family_protection
from modules.report_generator import generate_csv_report
from modules.ui import apply_coverwise_style, section_header


st.set_page_config(page_title="Family Protection | CoverWise", page_icon="👨‍👩‍👧", layout="wide")
apply_coverwise_style()
section_header(
    "FAMILY PROTECTION",
    "Estimate your household protection gap",
    "Enter the household details below. Calculations are illustrative.",
)

with st.form("family_protection_form"):
    family_size = st.number_input(
        "Number of family members",
        min_value=1,
        max_value=15,
        value=4,
    )
    family_members = []

    for index in range(family_size):
        st.markdown(f"**Member {index + 1}**")
        relation = st.selectbox(
            "Relationship",
            ["Primary earner", "Spouse", "Child", "Parent", "Other"],
            key=f"relation_{index}",
        )
        age = st.number_input(
            "Age",
            min_value=0,
            max_value=100,
            value=30 if index == 0 else 20,
            key=f"age_{index}",
        )
        income = st.number_input(
            "Annual income (₹)",
            min_value=0,
            value=600000 if index == 0 else 0,
            step=10000,
            key=f"income_{index}",
        )
        existing_health = st.number_input(
            "Existing health insurance (₹)",
            min_value=0,
            value=200000 if index == 0 else 0,
            step=50000,
            key=f"health_{index}",
        )
        responsibilities = st.number_input(
            "Financial responsibilities (₹)",
            min_value=0,
            value=0,
            step=50000,
            key=f"responsibility_{index}",
        )
        family_members.append({
            "relation": relation,
            "age": age,
            "income": income,
            "existing_health_cover": existing_health,
            "responsibilities": responsibilities,
        })

    existing_life_cover = st.number_input(
        "Existing life insurance (₹)",
        min_value=0,
        value=0,
        step=100000,
    )
    submitted = st.form_submit_button(
        "Calculate protection",
        width="stretch",
    )

if submitted:
    existing_health_cover = sum(
        member["existing_health_cover"] for member in family_members
    )
    responsibilities = sum(
        member["responsibilities"] for member in family_members
    )
    result = calculate_family_protection(
        family_members,
        existing_health_cover=existing_health_cover,
        existing_life_cover=existing_life_cover,
        outstanding_obligations=responsibilities,
    )
    st.session_state["family_result"] = result

    st.success("Illustrative analysis complete")
    metrics = st.columns(3)
    metrics[0].metric("Protection score", f"{result['protection_score']:.1f}/100")
    metrics[1].metric("Health gap", f"₹{result['health_gap']:,.0f}")
    metrics[2].metric("Life gap", f"₹{result['life_gap']:,.0f}")

    gauge = go.Figure(go.Indicator(
        mode="gauge+number",
        value=result["protection_score"],
        number={"suffix": "/100"},
        gauge={
            "axis": {"range": [0, 100]},
            "bar": {"color": "#183D35"},
            "steps": [
                {"range": [0, 50], "color": "#F2E4D8"},
                {"range": [50, 75], "color": "#DCE9DF"},
                {"range": [75, 100], "color": "#CDE2D2"},
            ],
        },
    ))
    gauge.update_layout(height=300, margin=dict(l=20, r=20, t=30, b=20))
    st.plotly_chart(gauge, width="stretch")

    gap_data = go.Figure()
    gap_data.add_bar(
        name="Existing",
        x=["Health", "Life"],
        y=[result["existing_health_cover"], result["existing_life_cover"]],
        marker_color="#183D35",
    )
    gap_data.add_bar(
        name="Gap",
        x=["Health", "Life"],
        y=[result["health_gap"], result["life_gap"]],
        marker_color="#D5A66F",
    )
    gap_data.update_layout(
        barmode="stack",
        yaxis_title="Amount (₹)",
        template="plotly_white",
        height=390,
    )
    st.plotly_chart(gap_data, width="stretch")

    if result["major_risks"]:
        st.subheader("Major financial risks")
        for risk in result["major_risks"]:
            st.warning(risk)

    st.subheader("Recommendations")
    for recommendation in result["recommendations"]:
        st.write("- " + recommendation)

    st.download_button(
        "Download family analysis CSV",
        data=generate_csv_report(family_result=result),
        file_name="coverwise_family_protection.csv",
        mime="text/csv",
    )
    st.caption(
        "Illustrative assumptions only. Review your needs with a qualified adviser."
    )