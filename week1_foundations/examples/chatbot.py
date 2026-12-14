import json
import os
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

st.set_page_config(page_title="My own LLM", page_icon="⁶🤷‍♂️⁷")
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
DATA_FILE = "chat_history.json"

def load_data():
    if not os.path.exists(DATA_FILE):
        return {"interactions":[]}
    try:
        with open(DATA_FILE) as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {"interactions":[]}

def save_interaction(query,response):
    data=load_data() #json to python dictionary 
    data["interactions"].append({"query": query,"response":response, "time":datetime.now().isoformat()})
    with open(DATA_FILE,"w") as f:
        json.dump(data,f,indent=4) #save everything abck to json

def clear_history():
    with open(DATA_FILE, "w") as f:
        json.dump({"interactions":[]}, f, indent = 4)
    st.session_state.chat = []
    st.session_state.question_count = 0

#UI part (streamlit)

st.title("Putin code (Claude Code ripoff) with saved history")
st.caption(f"Every chat is stored in {DATA_FILE}, you can open it while you chat ")

if "question_count" not in st.session_state:
    st.session_state.question_count = 0

if "chat" not in st.session_state:
    st.session_state.chat = []

for msg in st.session_state.chat:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if user_input := st.chat_input("Ask anything...."):
    st.session_state.question_count += 1
    st.session_state.chat.append({"role":"user","content":user_input})
    with st.chat_message("user"):
        st.markdown(user_input)
    try:
        response = client.models.generate_content(
            model = MODEL,
            contents = [types.Content(role="user", parts = [types.Part.from_text(text=user_input)])]
        )
        reply = response.text
    except Exception as e:
        reply = f" Sorry, there has been an error: {e}"
    st.session_state.chat.append({"role": "assistant", "content": reply})
    with st.chat_message("assistant"): #isse sirf message dikhte hai aur kuchh nhi hota
        st.markdown(reply)

    save_interaction(user_input, reply)

with st.sidebar:

    if st.button("Clear all  chat"):
        clear_history()
        st.rerun()

    st.header(f"Saved History\nQuestions asked: {st.session_state.question_count} ")

    for item in load_data()["interactions"][-10:]:
        st.markdown(f"You: {item['query']}\n\nPutin: {item['response'][:40]}... \n\n*{item['time'][:16]}*\n\n---")