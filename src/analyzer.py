from groq import Groq
import os
import streamlit as st

def analyze_resume(prompt):
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key or api_key == "your_groq_api_key_here":
        st.error("⚠️ GROQ_API_KEY is missing! Please configure it in your `.env` file.")
        st.stop()

    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4,       # higher = more distinct output per JD
        max_tokens=3500,
        response_format={"type": "json_object"}
    )
    return response.choices[0].message.content