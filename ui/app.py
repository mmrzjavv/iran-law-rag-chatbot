import sys
from pathlib import Path

import streamlit as st

sys.path.append(str(Path(__file__).resolve().parents[1]))

from rag.chatbot import ask_question, get_free_models
from rag.documents import TITLES, prepare_database

st.set_page_config(page_title="دستیار قوانین ایران", layout="wide")

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;700&display=swap');
    html, body, .stApp, .stMarkdown, p, h1, h2, h3, li, label, textarea, input {
        direction: rtl;
        text-align: right;
        font-family: Vazirmatn, sans-serif;
    }
    [data-testid="stSidebar"] {
        direction: rtl;
        text-align: right;
    }
    [data-testid="stChatMessage"] {
        direction: rtl;
        text-align: right;
    }
    [data-testid="stChatInput"] textarea {
        direction: rtl;
        text-align: right;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("دستیار قوانین ایران")
st.write("سوال خود را از روی این قوانین بپرسید.")

for title in TITLES.values():
    st.write("- " + title)

if "messages" not in st.session_state:
    st.session_state.messages = []

if "free_models" not in st.session_state:
    st.session_state.free_models = get_free_models()

model_name = st.sidebar.selectbox("مدل رایگان", st.session_state.free_models)

with st.spinner("در حال آماده سازی دیتابیس..."):
    prepare_database()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

question = st.chat_input("سوال خود را بنویسید")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        with st.spinner("در حال فکر کردن..."):
            answer, sources, used_model = ask_question(
                question, model_name, st.session_state.free_models, st.session_state.messages[:-1]
            )
        st.write(answer)
        if sources:
            st.write("منبع: " + " | ".join(sources))
        st.write("مدل: " + used_model)

    st.session_state.messages.append({"role": "assistant", "content": answer})
