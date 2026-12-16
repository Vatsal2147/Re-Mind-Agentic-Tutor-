"""MID-TERM task B - timebot.py  (fill in every TODO)

Save the time of every question in a JSON file. On every rerun, check whether any
question is older than QUIZ_AFTER_MINUTES and not yet quizzed -> quiz on it.
"""
import json
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
from google import genai
from google.genai import types
import streamlit as st
from streamlit_autorefresh import st_autorefresh

DATA_FILE = "timebot_memory.json"
QUIZ_AFTER_MINUTES = 10

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")

def load():
    if not os.path.exists(DATA_FILE):
        return {"items":[]}
    try:
        with open(DATA_FILE) as f:
            return json.load(f)
    except (json.JSONDecodeError, TypeError, KeyError, ValueError):
        return {"items":[]}
    
def to_gemini(msg):
    return [types.Content(role = "user" if m["role"]=="user" else "model", parts = [types.Part.from_text(text = m["content"])]) for m in msg]

def save(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data,f,indent = 2)

def make_quiz(item):
    """Ask Gemini for one quiz question about an old question + its answer."""
    prompt = (f'A student asked: "{item["query"]}"\n'
              f'They were told: "{item["answer"]}"\n'
              'Write ONE short quiz question testing whether they remember this. '
              'Return only the question.')
    return client.models.generate_content(model=MODEL, contents=prompt).text.strip()

def due_items(data, now=None):
    now = now or datetime.now()
    limit = timedelta(minutes = QUIZ_AFTER_MINUTES)
    
    result = []
    for item in data["items"]:
        if not item["quizzed"] and now-datetime.fromisoformat(item["asked_at"]) >= limit:
            result.append(item)
    return result

st.title("Timebot")
st_autorefresh(interval=10000, key="timer")
st.session_state.setdefault("messages", [])
if "data" not in st.session_state:
    st.session_state.data = load()
data = st.session_state.data

due = due_items(data)
if due:
    item = due[0]
    item["quizzed"] = True
    save(data)

    try:
        question = make_quiz(item)
        st.session_state.messages.append({"role":"assistant", "content": f"{question}"})
    except Exception:
        pass
    
for m in st.session_state.messages:
    st.chat_message(m["role"]).markdown(m["content"])

if user:= st.chat_input():
    st.session_state.messages.append({"role":"user", "content": user})
    st.chat_message("user").markdown(user)
    
    with st.spinner("Cosmopolitizing..."):
        resp = client.models.generate_content(model = MODEL, contents = to_gemini(st.session_state.messages))
    st.session_state.messages.append({"role": "assistant", "content" : resp.text})
    st.chat_message("assistant").markdown(resp.text)
    
    data["items"].append({"query": user, "answer":resp.text, "asked_at":datetime.now().isoformat(), "quizzed":False})
    save(data)
    st.rerun()





# TODO 4: build the chat UI. Store each question as
#   {"query": ..., "answer": ..., "asked_at": datetime.now().isoformat(), "quizzed": False}
# TODO 5: before showing the input box, call due_items(); if one is due, quiz on it.
# Hint for testing: set QUIZ_AFTER_MINUTES = 1 while developing.
