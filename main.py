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
    st.error("Groq API key is missing. Check Streamlit Secrets.")
    st.stop()

client = Groq(api_key=GROQ_API_KEY)

print("AI is ready!")

response = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=[
        {"role": "user", "content": "Hello! Who are you?"}
    ]
)

st.write(response.choices[0].message.content)