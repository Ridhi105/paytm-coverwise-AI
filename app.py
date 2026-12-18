import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from modules.answer_generator import PolicyAnswerGenerator
from modules.clause_segmenter import segment_pages
from modules.hybrid_retriever import HybridRetriever
from modules.pdf_reader import extract_pages_from_bytes
from modules.policy_health import analyze_policy_health
from modules.protection_gap import calculate_family_protection
from modules.ui import apply_coverwise_style, reset_policy_chat_history

st.set_page_config(
    page_title="CoverWise AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------
# COVERWISE DESIGN SYSTEM — forest / sage / warm white
# ---------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');

:root {
    --forest: #183D35;
    --forest-2: #244F43;
    --sage: #DCE9DF;
    --sage-soft: #EEF4EF;
    --canvas: #FAFAF7;
    --surface: #FFFFFF;
    --ink: #20312B;
    --muted: #68776F;
    --line: #DCE9DF;
    --gold: #C99B62;
    --danger: #B95D51;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
.stApp {
    background: var(--canvas);
    color: var(--ink);
}
[data-testid="stHeader"] {
    background: rgba(247,248,245,.88);
}
.block-container {
    max-width: 1320px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}
h1, h2, h3, h4 {
    color: var(--forest) !important;
    font-family: 'Manrope', sans-serif !important;
    letter-spacing: -0.45px;
}
p, li, label, .stMarkdown, [data-testid="stWidgetLabel"] p {
    color: var(--ink);
}
small, .stCaption, [data-testid="stCaptionContainer"] {
    color: var(--muted) !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: var(--forest);
    border-right: 1px solid #31594E;
}
section[data-testid="stSidebarNav"] {
    display: none;
}
section[data-testid="stSidebar"] * {
    color: #F5F8F5 !important;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background: transparent;
    border-radius: 10px;
    padding: 8px 10px;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: rgba(255,255,255,.10);
}
section[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,.18);
}
.sidebar-brand {
    font-family: 'Manrope', sans-serif;
    font-weight: 800;
    font-size: 25px;
    color: white;
    letter-spacing: -1px;
}
.sidebar-kicker {
    color: #BBD1C3;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.5px;
}

/* Hero and reusable cards */
.hero {
    background: #183D35;
    border-radius: 24px;
    padding: 42px 44px;
    color: white;
    border: 1px solid #315F50;
    box-shadow: 0 14px 35px rgba(24,61,53,.10);
}
.hero-kicker {
    color: #C5DDCC;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 12px;
}
.hero h1 {
    color: #FFFFFF !important;
    font-size: clamp(30px, 4vw, 46px);
    line-height: 1.12;
    margin: 0 0 14px 0;
}
.hero p {
    color: #E0EBE3 !important;
    font-size: 16px;
    line-height: 1.7;
    max-width: 720px;
    margin-bottom: 0;
}
.section-eyebrow {
    color: #668174;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}
.section-heading {
    color: var(--forest);
    font-family: 'Manrope', sans-serif;
    font-size: 25px;
    font-weight: 800;
    margin: 2px 0 6px;
}
.section-subtitle {
    color: var(--muted);
    font-size: 14px;
    margin-bottom: 18px;
}
.feature-card {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 17px;
    padding: 22px;
    min-height: 174px;
    box-shadow: 0 5px 18px rgba(32,49,43,.035);
}
.feature-icon {
    width: 40px;
    height: 40px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--sage-soft);
    font-size: 20px;
    margin-bottom: 13px;
}
.feature-card h3 {
    color: var(--forest) !important;
    font-size: 16px;
    margin: 0 0 8px;
}
.feature-card p {
    color: var(--muted) !important;
    font-size: 13px;
    line-height: 1.6;
    margin: 0;
}
.info-panel {
    background: var(--sage-soft);
    border: 1px solid #D9E6DB;
    border-radius: 15px;
    padding: 18px 20px;
}
.info-panel p {
    color: #496256 !important;
    margin: 4px 0 0;
    font-size: 13px;
}

/* Inputs and buttons */
.stTextInput input, .stNumberInput input, .stTextArea textarea {
    background: #FFFFFF !important;
    color: var(--ink) !important;
    border: 1px solid #D8E2DA !important;
    border-radius: 10px !important;
}
[data-baseweb="select"] > div {
    background: #FFFFFF !important;
    border-color: #D8E2DA !important;
    border-radius: 10px !important;
}
.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {
    background: var(--forest) !important;
    color: #FFFFFF !important;
    border: 1px solid var(--forest) !important;
    border-radius: 10px !important;
    min-height: 44px;
    font-weight: 700;
    transition: all .18s ease;
}
.stButton > button:hover, .stFormSubmitButton > button:hover,
.stDownloadButton > button:hover {
    background: var(--forest-2) !important;
    border-color: var(--forest-2) !important;
    color: #FFFFFF !important;
    transform: translateY(-1px);
}
div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-radius: 15px;
    padding: 17px 18px;
    box-shadow: 0 4px 14px rgba(32,49,43,.03);
}
[data-testid="stMetricLabel"] {
    color: var(--muted) !important;
}
[data-testid="stMetricValue"] {
    color: var(--forest) !important;
    font-family: 'Manrope', sans-serif;
}
div[data-testid="stForm"] {
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-radius: 18px;
    padding: 22px;
}
hr {
    border-color: var(--line);
}
.footer {
    color: #87958C;
    text-align: center;
    padding: 28px 10px 8px;
    font-size: 11px;
    letter-spacing: .4px;
}
</style>
""", unsafe_allow_html=True)

apply_coverwise_style()


def section_header(eyebrow, title, subtitle=None):
    st.markdown(
        f'<div class="section-eyebrow">{eyebrow}</div>'
        f'<div class="section-heading">{title}</div>',
        unsafe_allow_html=True,
    )
    if subtitle:
        st.markdown(f'<div class="section-subtitle">{subtitle}</div>', unsafe_allow_html=True)


# ---------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="sidebar-brand">◈ CoverWise</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-kicker">POLICY-TO-PEOPLE INTELLIGENCE</div>', unsafe_allow_html=True)
    st.divider()
    st.markdown("**WORKSPACE**")
    page = st.radio(
        "Navigate",
        [
            "Home",
            "Policy Upload",
            "Policy Intelligence",
            "Policy Assistant",
            "Policy Comparison",
            "Family Protection Analyzer",
            "Reports",
            "About CoverWise",
        ],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption("A clearer way to understand insurance.")
    st.caption("DEMO PROTOTYPE · INDIA")


page_routes = {
    "Policy Upload": "pages/01_Policy_Upload.py",
    "Policy Intelligence": "pages/02_Policy_Intelligence.py",
    "Policy Comparison": "pages/04_Policy_Comparison.py",
    "Reports": "pages/06_Reports.py",
}
if page in page_routes:
    st.switch_page(page_routes[page])


# ---------------------------------------------------------
# HOME
# ---------------------------------------------------------
if page == "Home":
    st.markdown("""
    <div class="hero">
        <div class="hero-kicker">AI-powered insurance intelligence</div>
        <h1>Understand your cover.<br>Protect what matters.</h1>
        <p>Insurance documents shouldn't require a specialist to understand.
        CoverWise helps make policy wording clearer, highlights important
        conditions, and connects explanations to supporting evidence.</p>
    </div>
    """, unsafe_allow_html=True)

    demo_result = calculate_family_protection(
        [{"age": 30, "income": 360000}, {"age": 25, "income": 0}],
        existing_health_cover=200000,
        existing_life_cover=0,
        outstanding_obligations=0,
    )
    family_result = st.session_state.get("family_result", demo_result)

    st.write("")
    section_header("YOUR PROTECTION SNAPSHOT", "Coverage overview",
                   "A quick view of the latest household analysis.")
    overview = st.columns(4)
    overview[0].metric(
        "Family protection score",
        f"{family_result['protection_score']:.1f}/100",
    )
    overview[1].metric(
        "Existing health cover",
        f"₹{family_result['existing_health_cover']:,.0f}",
    )
    overview[2].metric(
        "Health gap",
        f"₹{family_result['health_gap']:,.0f}",
    )
    overview[3].metric(
        "Financial risks",
        len(family_result["major_risks"]),
    )

    chart = go.Figure()
    chart.add_bar(
        name="Existing cover",
        x=["Health", "Life"],
        y=[
            family_result["existing_health_cover"],
            family_result["existing_life_cover"],
        ],
        marker_color="#183D35",
    )
    chart.add_bar(
        name="Coverage gap",
        x=["Health", "Life"],
        y=[family_result["health_gap"], family_result["life_gap"]],
        marker_color="#D5A66F",
    )
    chart.update_layout(
        barmode="stack",
        template="plotly_white",
        height=360,
        yaxis_title="Amount (₹)",
        margin=dict(l=20, r=20, t=35, b=20),
    )
    st.plotly_chart(chart, width="stretch")

    st.write("")
    section_header("YOUR COVER, MADE CLEAR", "Insurance clarity starts here",
                   "Explore the tools designed to make complex insurance information easier to understand.")

    c1, c2, c3 = st.columns(3, gap="medium")
    cards = [
        (c1, "📄", "Policy intelligence", "Understand complicated policy documents using their actual wording and page references."),
        (c2, "💬", "Ask your policy", "Ask questions about policy terms and get explanations grounded in document evidence."),
        (c3, "👨‍👩‍👧", "Family protection", "Explore illustrative health and life protection gaps using information you provide."),
    ]
    for col, icon, title, description in cards:
        with col:
            st.markdown(
                f'<div class="feature-card"><div class="feature-icon">{icon}</div>'
                f'<h3>{title}</h3><p>{description}</p></div>',
                unsafe_allow_html=True,
            )

    st.write("")
    section_header("A SIMPLE WORKFLOW", "From policy document to clearer decisions")
    steps = st.columns(3)
    workflow = [
        ("01", "Upload", "Add an insurance policy PDF."),
        ("02", "Understand", "Locate relevant clauses and simplify their meaning."),
        ("03", "Verify", "Check the original wording and supporting page references."),
    ]
    for col, (number, title, description) in zip(steps, workflow):
        with col:
            st.markdown(f"### {number}")
            st.markdown(f"**{title}**")
            st.caption(description)

    st.markdown("""
    <div class="info-panel">
        <strong>Responsible AI, by design</strong>
        <p>CoverWise is intended to explain policy wording, not invent benefits.
        If supporting evidence is unavailable, the system should say so clearly.</p>
    </div>
    """, unsafe_allow_html=True)
    st.write("")
    st.warning("Demonstration prototype only. CoverWise is not an insurer, licensed insurance adviser, or claims approval authority.")


# ---------------------------------------------------------
# FAMILY PROTECTION ANALYZER
# ---------------------------------------------------------
elif page == "Family Protection Analyzer":
    section_header("HOUSEHOLD PLANNING", "Family Protection Analyzer",
                   "Explore an illustrative view of your household's health and life protection gaps.")

    with st.form("family_analysis"):
        st.subheader("Tell us about your household")
        left, right = st.columns(2, gap="large")
        with left:
            age = st.number_input("Primary earning member's age", min_value=18, max_value=100, value=30)
            family_size = st.number_input("Family members", min_value=1, max_value=15, value=4)
            income = st.number_input("Annual household income (₹)", min_value=0, value=360000, step=10000)
            dependants = st.number_input("Financial dependants", min_value=0, max_value=15, value=3)
        with right:
            health_cover = st.number_input("Existing health insurance (₹)", min_value=0, value=200000, step=50000)
            life_cover = st.number_input("Existing life insurance (₹)", min_value=0, value=0, step=100000)
            loans = st.number_input("Outstanding financial obligations (₹)", min_value=0, value=0, step=50000)

        consent = st.checkbox("I understand that this is an illustrative calculation.")
        submitted = st.form_submit_button("Analyze protection", width="stretch")

    if submitted:
        if not consent:
            st.error("Please accept the illustrative calculation disclaimer.")
        else:
            family_members = [
                {
                    "age": age,
                    "income": income,
                    "responsibilities": loans,
                }
            ]
            family_members.extend(
                {"age": 25, "income": 0, "responsibilities": 0}
                for _ in range(family_size - 1)
            )
            result = calculate_family_protection(
                family_members,
                existing_health_cover=health_cover,
                existing_life_cover=life_cover,
                outstanding_obligations=loans,
            )
            st.session_state["family_result"] = result

            st.write("")
            section_header("YOUR RESULTS", "Illustrative protection overview",
                           "These figures use demonstration assumptions and are not personalized insurance advice.")
            a, b, c = st.columns(3)
            a.metric("Existing health cover", f"₹{health_cover:,.0f}")
            b.metric("Health benchmark", f"₹{result['health_requirement']:,.0f}")
            c.metric("Illustrative health gap", f"₹{result['health_gap']:,.0f}")
            d, e, f = st.columns(3)
            d.metric("Existing life cover", f"₹{life_cover:,.0f}")
            e.metric("Life benchmark", f"₹{result['life_requirement']:,.0f}")
            f.metric("Illustrative life gap", f"₹{result['life_gap']:,.0f}")

            fig = go.Figure()
            fig.add_trace(go.Bar(
                name="Existing cover", x=["Health", "Life"],
                y=[health_cover, life_cover], marker_color="#285849",
            ))
            fig.add_trace(go.Bar(
                name="Illustrative gap", x=["Health", "Life"],
                y=[result["health_gap"], result["life_gap"]], marker_color="#D5A66F",
            ))
            fig.update_layout(
                barmode="stack",
                title="Existing cover compared with illustrative benchmark",
                yaxis_title="Amount (₹)",
                template="plotly_white",
                height=390,
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                font=dict(family="DM Sans", color="#20312B"),
                legend=dict(orientation="h", y=1.12, x=0),
                margin=dict(l=20, r=20, t=75, b=20),
            )
            st.plotly_chart(fig, width="stretch")

            report = pd.DataFrame([{
                "Age": age,
                "Family Members": family_size,
                "Dependants": dependants,
                "Annual Income": income,
                "Health Cover": health_cover,
                "Life Cover": life_cover,
                "Financial Obligations": loans,
                "Illustrative Health Benchmark": result["health_requirement"],
                "Illustrative Health Gap": result["health_gap"],
                "Illustrative Life Benchmark": result["life_requirement"],
                "Illustrative Life Gap": result["life_gap"],
            }])
            st.download_button(
                "Download analysis report (CSV)",
                data=report.to_csv(index=False),
                file_name="coverwise_analysis.csv",
                mime="text/csv",
            )
            st.info("The benchmarks are demonstration assumptions, not actuarial calculations or personalized insurance advice.")


# ---------------------------------------------------------
# POLICY ASSISTANT
# ---------------------------------------------------------
elif page == "Policy Assistant":
    section_header("POLICY-TO-PEOPLE INTELLIGENCE", "Policy Assistant",
                   "Ask questions about policy wording and verify explanations against the source document.")

    retriever = st.session_state.get("policy_retriever")

    if retriever is None:
        uploaded_file = st.file_uploader(
            "Upload a health policy PDF",
            type=["pdf"],
            key="dashboard_policy_upload",
        )
        if st.button("Build policy assistant"):
            if uploaded_file is None:
                st.error("Upload a PDF before building the assistant.")
            else:
                try:
                    pdf_bytes = uploaded_file.getvalue()
                    pages = extract_pages_from_bytes(pdf_bytes)
                    chunks = segment_pages(pages)
                    retriever = HybridRetriever(top_k=5)
                    retriever.index_documents(chunks)
                    analysis = analyze_policy_health(chunks)
                    reset_policy_chat_history(st.session_state, pdf_bytes)
                    st.session_state["policy_retriever"] = retriever
                    st.session_state["policy_chunks"] = chunks
                    st.session_state["policy_pages"] = pages
                    st.session_state["policy_analysis"] = analysis
                    st.session_state["policy_name"] = uploaded_file.name
                    st.success(f"Policy ready: {uploaded_file.name}")
                    st.rerun()
                except (ValueError, RuntimeError, OSError) as error:
                    st.error(str(error))
    else:
        st.success(
            f"Policy ready: {st.session_state.get('policy_name', 'Uploaded PDF')}"
        )
        if "assistant_history" not in st.session_state:
            st.session_state["assistant_history"] = []

        for message in st.session_state["assistant_history"]:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
                for evidence in message.get("evidence", []):
                    with st.expander(
                        f"{evidence['heading']} · Page {evidence['page_reference']}"
                    ):
                        st.write(evidence["text"])

        question = st.chat_input("Ask a question about your uploaded policy")
        if question:
            try:
                response = PolicyAnswerGenerator(retriever).generate_answer(question)
                st.session_state["assistant_history"].append({
                    "role": "user",
                    "content": question,
                })
                st.session_state["assistant_history"].append({
                    "role": "assistant",
                    "content": response["simple_explanation"],
                    "evidence": response["evidence"],
                })
            except (RuntimeError, ValueError) as error:
                st.session_state["assistant_history"].append({
                    "role": "assistant",
                    "content": f"Unable to answer: {error}",
                    "evidence": [],
                })
            st.rerun()


# ---------------------------------------------------------
# ABOUT
# ---------------------------------------------------------
elif page == "About CoverWise":
    section_header(
        "ABOUT THE PROJECT",
        "Making insurance easier to understand",
        "Paytm CoverWise AI is a demonstration platform for reviewing health insurance documents and household protection needs.",
    )

    st.markdown("""
    <div class="info-panel">
        <strong>Project purpose</strong>
        <p>CoverWise helps ordinary users locate policy wording, understand
        important clauses, compare detected policy topics, and explore
        illustrative family protection gaps. It connects explanations to
        supporting document evidence whenever that evidence is available.</p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    section_header(
        "TECHNOLOGY AND METHODOLOGY",
        "How CoverWise works",
    )

    tech_left, tech_right = st.columns(2, gap="large")
    with tech_left:
        st.markdown("""
        **Document processing**

        - PyMuPDF extracts text and font/style information from PDF pages.
        - A hybrid clause segmenter combines numbering, keyword, bold,
          font-size, title-case, and sentence-shape signals.
        - Original page numbers are retained for every extracted clause.
        """)
        st.markdown("""
        **Policy analysis**

        - Hybrid retrieval uses TF-IDF keyword matching and intent-aware
          reranking.
        - The assistant selects clauses relevant to the question and
          presents exact supporting wording.
        - Unsupported questions return an insufficient-evidence response.
        """)

    with tech_right:
        st.markdown("""
        **Protection analysis**

        - The family tool uses explicit demonstration assumptions.
        - Health and life protection gaps are calculated from user inputs.
        - Plotly charts and CSV exports present the resulting information.
        """)
        st.markdown("""
        **Application stack**

        - Python and Streamlit for the application
        - PyMuPDF for PDF extraction
        - scikit-learn for TF-IDF retrieval
        - Pandas for report data
        - Plotly for interactive charts
        """)

    st.write("")
    section_header(
        "LIMITATIONS",
        "What CoverWise cannot confirm",
    )

    st.warning(
        "CoverWise is not an insurer, insurance intermediary, licensed "
        "insurance adviser, or claims approval authority."
    )
    st.markdown("""
    - **OCR:** Image-only or scanned PDFs require OCR. The current
      application extracts selectable text and does not perform OCR.
    - **Retrieval:** TF-IDF retrieval is lexical. Questions using
      unfamiliar synonyms or substantially different wording may not
      retrieve the intended clause.
    - **Formatting:** Dense tables, unusual layouts, and inconsistent
      heading styles can reduce segmentation accuracy.
    - **Evidence:** The assistant cannot confirm information that is not
      present in the uploaded document.
    - **Financial calculations:** Family protection figures are
      illustrative assumptions, not actuarial or personalized advice.
    - **Policy decisions:** Users should verify important decisions against
      the complete policy wording, schedule, endorsements, and insurer.
    """)

    st.subheader("Responsible use")
    st.success(
        "POLICY-TO-PEOPLE INTELLIGENCE — explanations should remain "
        "traceable to the uploaded policy wording."
    )


st.markdown("""
<div class="footer">
    COVERWISE AI · POLICY-TO-PEOPLE INTELLIGENCE<br>
    Understand your insurance before you need it.
</div>
""", unsafe_allow_html=True)
