"""Compatibility entry point for the CoverWise policy assistant."""

import streamlit as st


st.set_page_config(
    page_title="CoverWise Policy Assistant",
    page_icon="💬",
    layout="wide",
)
st.switch_page("pages/03_Ask_CoverWise.py")