import os
import time
import streamlit as st
import prompts
from streamlit_autorefresh import st_autorefresh
from llm import LLM
from tutor import Tutor, DAY_SECONDS
from env import GAPS
from memory_model import GRADE_NAMES
from dashboard import render_dashboard
from ui import apply_theme
from playground import render_playground

st.set_page_config(
    page_title="Re-Mind 2.0",
    page_icon="🧠",
    layout="wide"
)

apply_theme()

# st_autorefresh(interval=5000, key="revision_timer")

with st.sidebar:
    st.title("yaadHai?")
    page = st.radio(
    "Navigation",
    ["Chat", "Analytics"],
    label_visibility="collapsed"
)

    mode = st.radio(
        "Teaching mode",
        ["Direct", "Socratic"]
    )

    sched = st.radio(
        "Revision scheduler",
        ["rl", "leitner"]
    )

    st.caption(f"Demo: 1 day = {DAY_SECONDS:g} seconds")
    st.divider()

    if st.button(
    "🧪 How it works",
    use_container_width=True
    ):
        st.session_state.show_playground = True
    
if st.session_state.get("show_playground", False):

    if st.button("← Return to workspace"):
        st.session_state.show_playground = False
        st.rerun()

    render_playground()
    st.stop()
    


if "tutor" not in st.session_state:
    st.session_state.tutor = Tutor(
        LLM(),
        store_path=None,
        q_path=None,
        pretrained_path=os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "q_table.json"
        ),
        scheduler=sched,
        learn_online=True
    )



st.session_state.tutor.scheduler = sched

st.session_state.setdefault("messages", [])
st.session_state.setdefault("quiz", None)

tutor = st.session_state.tutor
llm = tutor.llm
if page == "Analytics":
    render_dashboard(tutor)
    st.stop()

st.title("yaadHai?")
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

    with st.chat_message("user"):
        st.markdown(user)

    if st.session_state.quiz is not None:
        quiz = st.session_state.quiz

        # SPINNER 1: Quiz assessment
        with st.spinner("Triangulating..."):
            result = tutor.grade_and_learn(
                quiz["item"],
                quiz["question"],
                user
            )

        if result is None:
            reply = "Assessment failed. Please try again."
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
            prompts.DIRECT if mode == "Direct"
            else prompts.SOCRATIC
        )

        # SPINNER 2: Normal conversation
        with st.spinner("Triangulating..."):
            reply = llm.chat(
                st.session_state.messages[-12:],
                system=system
            )

            if not llm.offline:
                tutor.remember(user, reply)

    st.session_state.messages.append({
        "role": "assistant",
        "content": reply
    })

    st.rerun()