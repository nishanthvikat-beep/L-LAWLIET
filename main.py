
import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

try:
    GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
except (KeyError, FileNotFoundError):
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    st.error("Groq API key is missing.")
    st.stop()

client = Groq(api_key=GROQ_API_KEY)

st.title("L - AI")
st.caption("Your personal AI assistant")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

if prompt := st.chat_input("Ask me anything..."):

    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = client.chat.completions.create(
                model="openai/gpt-oss-20b",
                messages=st.session_state.messages
            )

            answer = response.choices[0].message.content
            st.write(answer)

    st.session_state.messages.append(
        {"role": "assistant", "content": answer}
    )
