import os
import time
import streamlit as st
import prompts

from llm import LLM
from tutor import Tutor, DAY_SECONDS
from env import GAPS
from memory_model import GRADE_NAMES

st.set_page_config(
    page_title="Re-Mind 2.0",
    page_icon="🧠",
    layout="wide"
)

with st.sidebar:
    st.title("Re-Mind 2.0")

    mode = st.radio(
        "Teaching mode",
        ["Direct", "Socratic"]
    )

    sched = st.radio(
        "Revision scheduler",
        ["RL Agent", "Leitner"]
    )

    st.caption(f"Demo: 1 day = {DAY_SECONDS:g} seconds")
    
if "tutor" not in st.session_state:
    os.makedirs("data", exist_ok=True)

    st.session_state.tutor = Tutor(
        LLM(),
        store_path="data/memory.json",
        q_path="data/q_table.json",
        scheduler=sched
    )

st.session_state.tutor.scheduler = sched

st.session_state.setdefault("messages", [])
st.session_state.setdefault("quiz", None)

tutor = st.session_state.tutor
llm = tutor.llm

st.title("Re-Mind")
st.caption("Your adaptive AI learning companion")

if llm.offline:
    st.warning("Gemini is currently in offline mode.")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        
due = tutor.due_items()

if due and st.session_state.quiz is None:
    item = due[0]
    question = tutor.make_quiz(item)

    st.session_state.quiz = {
        "item": item,
        "question": question
    }

    st.session_state.messages.append({
        "role": "assistant",
        "content": f"**Recall check:**\n\n{question}"
    })

    st.rerun()
    
placeholder = (
    "Answer the recall question..."
    if st.session_state.quiz is not None
    else "Ask me anything..."
)

if user := st.chat_input(placeholder):

    st.session_state.messages.append({
        "role": "user",
        "content": user
    })
    
    if st.session_state.quiz is not None:
        quiz = st.session_state.quiz

        result = tutor.grade_and_learn(
            quiz["item"],
            quiz["question"],
            user
        )

        if result is None:
            reply = "Assessment failed. Please try answering again."
        else:
            grade, feedback, reward, gap = result

            reply = (
                f"**Grade:** {GRADE_NAMES[grade]}\n\n"
                f"{feedback}\n\n"
                f"**Reward:** {reward:.2f}\n\n"
                f"**Next revision:** {gap} days"
            )

            st.session_state.quiz = None
            
    else:
        system = (
            prompts.DIRECT
            if mode == "Direct"
            else prompts.SOCRATIC
        )

        reply = llm.chat(
            st.session_state.messages[-12:],
            system=system
        )

        if not llm.offline:
            item = tutor.remember(user, reply)

            gap = GAPS[item["gap_action"]]

            reply += (
                f"\n\n**Saved concept:** {item['topic']}"
                f"\n\n**Next revision:** {gap} days"
            )
    st.session_state.messages.append({
        "role": "assistant",
        "content": reply
    })

    st.rerun()