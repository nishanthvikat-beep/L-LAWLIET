import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

import streamlit as st

try:
    GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
except (KeyError, FileNotFoundError):
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")

client = Groq(
    api_key=GROQ_API_KEY
)


print("AI is ready!")

response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[
        {"role": "user", "content": "Hello! Who are you?"}
    ]
)

print(response.choices[0].message.content)