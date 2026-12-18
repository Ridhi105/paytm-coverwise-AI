import streamlit as st

from modules.answer_generator import PolicyAnswerGenerator
from modules.ui import apply_coverwise_style, section_header


st.set_page_config(page_title="Ask CoverWise | CoverWise", page_icon="💬", layout="wide")
apply_coverwise_style()
section_header(
    "AI POLICY ASSISTANT",
    "Ask your uploaded policy",
    "Answers are grounded in retrieved policy wording and page references.",
)

retriever = st.session_state.get("policy_retriever")

if retriever is None:
    st.info("Upload a policy before asking questions.")
    if st.button("Go to policy upload"):
        st.switch_page("pages/01_Policy_Upload.py")
else:
    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = []

    if st.button("Clear conversation"):
        st.session_state["chat_history"] = []

    for message in st.session_state["chat_history"]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message["role"] == "assistant":
                for evidence in message.get("evidence", []):
                    with st.expander(
                        f"{evidence['heading']} · Page {evidence['page_reference']}"
                    ):
                        st.write(evidence["text"])

    question = st.chat_input("Ask about waiting periods, exclusions, claims, or coverage")

    if question:
        st.session_state["chat_history"].append({
            "role": "user",
            "content": question,
        })

        try:
            response = PolicyAnswerGenerator(retriever).generate_answer(question)
            st.session_state["chat_history"].append({
                "role": "assistant",
                "content": response["simple_explanation"],
                "evidence": response["evidence"],
            })
        except (RuntimeError, ValueError) as error:
            st.session_state["chat_history"].append({
                "role": "assistant",
                "content": f"Unable to answer: {error}",
                "evidence": [],
            })

        st.rerun()