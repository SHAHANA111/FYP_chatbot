import streamlit as st
from backend.rag_pipeline import get_answer

# ---------- SETUP ----------
st.set_page_config(page_title="🎓 GCUF Chatbot", layout="wide")

# Session state initialization
if "messages" not in st.session_state:
    st.session_state.messages = []

if "user_input" not in st.session_state:
    st.session_state.user_input = ""

# ---------- SIDEBAR ----------
with st.sidebar:
    st.title("⚙️ Settings")
    mode = st.radio("Choose Mode", ["🌞 Light", "🌙 Dark"])

    if st.button("🧹 Clear Chat"):
        st.session_state.messages = []

    st.markdown("---")
    st.markdown("**ℹ️ About**")
    st.markdown("Ask anything about **GCUF Admissions**. This chatbot uses RAG and LLMs to answer your queries!")

# ---------- THEME STYLE ----------
if mode == "🌙 Dark":
    st.markdown(
        """
        <style>
        body { background-color: #0e1117; color: white; }
        .stChatMessage { background-color: #1e222a !important; }
        </style>
        """, unsafe_allow_html=True
    )

# ---------- MAIN TITLE ----------
st.title("🎓 GCUF Context Aware Chatbot")
st.markdown("Ask your questions about **GCUF Admissions** below!")

# ---------- CHAT HISTORY DISPLAY ----------
for chat in st.session_state.messages:
    avatar = "🧑‍🎓" if chat["role"] == "user" else "🤖"
    with st.chat_message(chat["role"], avatar=avatar):
        st.markdown(chat["content"])

# ---------- INPUT SECTION ----------
col1, col2 = st.columns([10, 1])

with col1:
    st.session_state.user_input = st.text_input(
        "Your question", value=st.session_state.user_input, key="user_input_input"
    )

with col2:
    if st.button("❌"):
        st.session_state.user_input = ""
        # st.experimental_rerun()

# ---------- HANDLE SUBMIT ----------
if st.session_state.user_input:
    # Show user message
    st.session_state.messages.append({
        "role": "user",
        "content": st.session_state.user_input
    })
    with st.chat_message("user", avatar="🧑‍🎓"):
        st.markdown(st.session_state.user_input)

    # Get and show bot response
    with st.spinner("🤖 Thinking..."):
        response = get_answer(st.session_state.user_input)

    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })
    with st.chat_message("assistant", avatar="🤖"):
        st.markdown(response)

    # Clear input
    st.session_state.user_input = ""
    # st.experimental_rerun()
