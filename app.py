import streamlit as st
from backend.rag_pipeline import get_answer

st.set_page_config(page_title="GCUF Admission Chatbot", layout="centered")

st.title("🎓 GCUF Admission Chatbot")
st.markdown("Ask any question about **GCUF admissions**!")

user_input = st.text_input("Your Question", "")

if st.button("Ask") and user_input:
    with st.spinner("Thinking..."):
        response = get_answer(user_input)
        st.success(response)
