"""MID-TERM task A - counterbot.py  (fill in every TODO)

The bot answers normally, counts the student's questions and - WITHOUT being asked -
quizzes them on a random one of the last N questions when the counter hits N.
"""
import os
import random
import json


import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
N = 5

GRADE_PROMPT = """You are a strict but VERY fair examiner.
Key fact: {fact}
Question: {question}
Student answer: {answer}
Return JSON: {{"grade": 0|1|2|3|4, "feedback": "<one sentence>"}}
0 = completely wrong or no answer, 1 = mostly wrong, only a small related fragment,
2 = partly right but missing key parts or hesitant, 3 = mostly correct with a minor gap or imprecision,
4 = fully and clearly correct."""

def start_quiz():
    #if counter hits N then make a quiz and store it in pending quiz.
    if len(st.session_state.recent_questions)<N:
        return
    topic = random.choice(st.session_state.recent_questions)
    quiz_prompt = (f'The student has earlier asked you: "{topic}". Write one short quiz question '
                   'testing that topic, plus the correct answer. '
                   'Return in the JSON format: {"question": "...", "fact": "..."}')
    response = client.models.generate_content(model = MODEL, contents = quiz_prompt, config= types.GenerateContentConfig(response_mime_type ="application/json"))
    try:
        quiz = json.loads(response.text)
        st.session_state.pending_quiz = {"question":quiz["question"], "fact": quiz["fact"]}
        st.session_state.messages.append(
            {"role":"assistant", "content": quiz["question"]}
        )
        st.chat_message("assistant").markdown(quiz["question"])
    except (json.JSONDecodeError, TypeError, ValueError):
        pass
    st.session_state.recent_questions = []        
    
    
def grade(fact,question,answer):
    resp = client.models.generate_content(
        model = MODEL,
        contents = GRADE_PROMPT.format(fact = fact, question = question, answer = answer),
        config = types.GenerateContentConfig(response_mime_type="application/json", temperature = 0),

    )
    #resp contains the grading like "2" "good well done" somethin glike this which we can convert into json easily.
    try:
        data = json.loads(resp.text)
        return int(data["grade"]), data.get("feedback", "")
    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        return -1, "could not parse grade - defaulting to -1"
    
def to_gemini(messages):
    return[types.Content(role = "user" if m["role"]=="user" else "model", parts =[types.Part.from_text(text=m["content"])]) for m in messages]

st.title("Counterbot")
st.session_state.setdefault("messages", [])
st.session_state.setdefault("recent_questions", [])
st.session_state.setdefault("pending_quiz", None)   # {"topic":..., "question":...}

for m in st.session_state.messages:
    st.chat_message(m["role"]).markdown(m["content"])

if user := st.chat_input():
    st.session_state.messages.append({"role": "user", "content": user})   
    st.chat_message("user").markdown(user) 
    if st.session_state.pending_quiz:
        # ye wo branch hai jaha par user asnwer karega
        quiz = st.session_state.pending_quiz
        score, feedback = grade(quiz["fact"], quiz["question"], user)
        if score == -1:
            msg = "Sorry, I couldn't grade that one"          
        else:
            msg = f"Grade: {score}/4\nFeedback: {feedback}"
        with st.spinner("Triagulating..."):
            st.session_state.messages.append({"role":"assistant", "content": msg})
        
        st.chat_message("assistant").markdown(msg)
        st.session_state.pending_quiz = None #this is a dictionary that will hold the question and the fact 
        # maybe_start_quiz()
        pass
    else:
        with st.spinner("Triagulating..."):
            resp = client.models.generate_content(model = MODEL, contents = to_gemini(st.session_state.messages))
        st.session_state.messages.append({"role": "assistant", "content":resp.text})
        st.chat_message("assistant").markdown(resp.text) #i directly displayed the bots response instead of depending upon the prgoram to run a new cycle on every interaction, just like we had done in the previous examples
        st.session_state.recent_questions.append(user)
        start_quiz()
        
        pass
    # st.rerun()
