"""Shared Streamlit styling helpers for CoverWise pages."""

import hashlib

import streamlit as st


def apply_coverwise_style():
    """Apply the CoverWise design system to a Streamlit page."""

    st.markdown(
        """
        <style>
        :root {
            --forest: #183D35;
            --sage: #DCE9DF;
            --off-white: #FAFAF7;
            --gold: #D5A66F;
            --input-text: #26332F;
            --helper: #64748B;
            --placeholder: #94A3B8;
            --ink: #26332F;
            --muted: #64748B;
            --line: #DCE9DF;
        }
        html, body, [class*="css"] {
            font-family: "DM Sans", sans-serif;
        }
        .stApp {
            background: var(--off-white);
            color: var(--ink);
        }
        [data-testid="stAppViewContainer"],
        [data-testid="stMainBlockContainer"] {
            background: var(--off-white);
        }
        .block-container {
            max-width: 1320px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }
        h1, h2, h3 {
            color: var(--forest) !important;
            font-family: "Manrope", sans-serif !important;
        }
        p, li {
            color: var(--ink);
        }
        [data-testid="stWidgetLabel"],
        [data-testid="stWidgetLabel"] p,
        [data-testid="stWidgetLabel"] label,
        div[data-testid="stCheckbox"] label p,
        div[data-testid="stRadio"] label p,
        div[data-testid="stSelectbox"] label p,
        div[data-testid="stMultiSelect"] label p,
        div[data-testid="stSlider"] label p,
        div[data-testid="stDateInput"] label p,
        div[data-testid="stTimeInput"] label p {
            color: var(--forest) !important;
        }
        [data-testid="stCaptionContainer"],
        [data-testid="stCaptionContainer"] p,
        [data-testid="stHelpText"],
        [data-testid="stHelpText"] p,
        small {
            color: var(--helper) !important;
        }
        [data-testid="stWidgetLabel"] p {
            font-weight: 600;
        }

        /* Form controls */
        div[data-testid="stNumberInput"] [data-baseweb="input"],
        div[data-testid="stTextInput"] [data-baseweb="input"],
        div[data-testid="stTextArea"] [data-baseweb="textarea"],
        div[data-testid="stDateInput"] [data-baseweb="input"],
        div[data-testid="stTimeInput"] [data-baseweb="input"],
        div[data-testid="stNumberInput"] [data-testid="stNumberInputContainer"],
        div[data-testid="stTextInput"] [data-testid="stTextInputRootElement"],
        div[data-testid="stTextArea"] [data-testid="stTextAreaRootElement"] {
            background: #FFFFFF !important;
            border-color: var(--sage) !important;
            color: var(--input-text) !important;
        }
        div[data-testid="stNumberInput"] input,
        div[data-testid="stTextInput"] input,
        div[data-testid="stTextArea"] textarea,
        div[data-testid="stDateInput"] input,
        div[data-testid="stTimeInput"] input {
            background: #FFFFFF !important;
            color: var(--input-text) !important;
            caret-color: var(--forest) !important;
            -webkit-text-fill-color: var(--input-text) !important;
        }
        div[data-testid="stNumberInput"] input::placeholder,
        div[data-testid="stTextInput"] input::placeholder,
        div[data-testid="stTextArea"] textarea::placeholder {
            color: var(--placeholder) !important;
            opacity: 1 !important;
        }
        div[data-testid="stNumberInput"] [data-baseweb="input"]:focus-within,
        div[data-testid="stTextInput"] [data-baseweb="input"]:focus-within,
        div[data-testid="stTextArea"] [data-baseweb="textarea"]:focus-within,
        div[data-testid="stDateInput"] [data-baseweb="input"]:focus-within,
        div[data-testid="stTimeInput"] [data-baseweb="input"]:focus-within,
        div[data-testid="stNumberInput"] [data-testid="stNumberInputContainer"]:focus-within,
        div[data-testid="stTextInput"] [data-testid="stTextInputRootElement"]:focus-within,
        div[data-testid="stTextArea"] [data-testid="stTextAreaRootElement"]:focus-within {
            border-color: var(--forest) !important;
            box-shadow: 0 0 0 1px var(--forest) !important;
        }

        /* Selectboxes, multiselects, and dropdown menus */
        div[data-testid="stSelectbox"] [data-baseweb="select"] > div,
        div[data-testid="stMultiSelect"] [data-baseweb="select"] > div,
        div[data-testid="stSelectbox"] > div > div,
        div[data-testid="stMultiSelect"] > div > div,
        div[data-testid="stMultiSelect"] [data-testid="stMultiSelectTagsContainer"] {
            background: #FFFFFF !important;
            border-color: var(--sage) !important;
            color: var(--input-text) !important;
        }
        div[data-testid="stSelectbox"] [data-baseweb="select"] span,
        div[data-testid="stMultiSelect"] [data-baseweb="select"] span,
        div[data-testid="stSelectbox"] [data-baseweb="select"] div,
        div[data-testid="stMultiSelect"] [data-baseweb="select"] div,
        div[data-testid="stSelectbox"] input,
        div[data-testid="stMultiSelect"] input {
            color: var(--input-text) !important;
        }
        ul[role="listbox"] {
            background: #FFFFFF !important;
            border: 1px solid var(--sage) !important;
        }
        li[role="option"] {
            background: #FFFFFF !important;
            color: var(--input-text) !important;
        }
        li[role="option"][aria-selected="true"],
        li[role="option"]:hover {
            background: var(--sage) !important;
            color: var(--forest) !important;
        }

        /* Sliders */
        div[data-testid="stSlider"] [data-baseweb="slider"] [role="slider"] {
            background: var(--forest) !important;
            border: 2px solid #FFFFFF !important;
            box-shadow: 0 0 0 1px var(--forest) !important;
        }
        div[data-testid="stSlider"] [data-baseweb="slider"] {
            color: var(--forest) !important;
        }
        div[data-testid="stSlider"] [data-baseweb="slider"] > div > div:first-child {
            background: var(--sage) !important;
        }

        /* Tabs and metrics */
        div[data-testid="stTabs"] button[role="tab"] {
            color: var(--helper) !important;
        }
        div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
            color: var(--forest) !important;
            border-bottom-color: var(--forest) !important;
        }
        [data-testid="stMetricLabel"],
        [data-testid="stMetricLabel"] p {
            color: var(--muted) !important;
        }
        [data-testid="stMetricValue"] {
            color: var(--forest) !important;
        }

        /* Sidebar */
        section[data-testid="stSidebar"] {
            background: var(--forest);
        }
        section[data-testid="stSidebar"] *,
        section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
        section[data-testid="stSidebar"] div[data-testid="stRadio"] label p {
            color: #FFFFFF !important;
        }
        section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
            color: #DCE9DF !important;
        }

        [data-testid="stMetric"] {
            background: #FFFFFF;
            border: 1px solid var(--line);
            border-radius: 15px;
            padding: 17px 18px;
        }
        div[data-testid="stForm"] {
            background: #FFFFFF;
            border: 1px solid var(--line);
            border-radius: 18px;
            padding: 22px;
        }
        .stButton > button, .stFormSubmitButton > button,
        .stDownloadButton > button {
            background: var(--forest) !important;
            color: #FFFFFF !important;
            border: 1px solid var(--forest) !important;
            border-radius: 10px !important;
            min-height: 44px;
            font-weight: 700;
        }
        .stButton > button:hover, .stFormSubmitButton > button:hover,
        .stDownloadButton > button:hover {
            background: #244F43 !important;
            color: #FFFFFF !important;
        }
        .coverwise-note {
            background: #EEF4EF;
            border: 1px solid #D9E6DB;
            border-radius: 15px;
            padding: 16px 18px;
            color: #496256;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def section_header(eyebrow, title, subtitle=None):
    """Render a compact CoverWise section heading."""

    st.markdown(
        f'<div style="color:#668174;font-size:11px;font-weight:800;">'
        f'{eyebrow}</div>'
        f'<h2 style="margin-top:4px;">{title}</h2>',
        unsafe_allow_html=True,
    )
    if subtitle:
        st.caption(subtitle)


def reset_policy_chat_history(session_state, pdf_bytes):
    """Clear chat histories only when the uploaded PDF content changes."""

    fingerprint = hashlib.sha256(pdf_bytes).hexdigest()

    if session_state.get("policy_fingerprint") == fingerprint:
        return

    session_state["chat_history"] = []
    session_state["assistant_history"] = []
    session_state["policy_fingerprint"] = fingerprint
