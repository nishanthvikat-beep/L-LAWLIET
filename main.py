import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

GROQ_API_KEY = st.secrets.get("GROQ_API_KEY") or os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    st.error("Groq API key is missing. Check Streamlit Secrets.")
    st.stop()

client = Groq(api_key=GROQ_API_KEY)

print("AI is ready!")

response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[
        {"role": "user", "content": "Hello! Who are you?"}
    ]
)

print(response.choices[0].message.content)