
# import os
# import sys

# sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# import streamlit as st

# from remind import prompts
# from remind.llm import LLM
# from remind.tutor import Tutor, DAY_SECONDS
# from remind.env import GAPS
# from remind.memory_model import GRADE_NAMES

# st.set_page_config(page_title="Re-Mind", page_icon="🧠", layout="wide")

# with st.sidebar:
#     st.title("🧠 Re-Mind")
#     mode = st.radio("Tutor mode", ["Direct", "Socratic"], horizontal=True)
#     sched = st.radio("Scheduler", ["rl", "leitner"], horizontal=True)
#     st.caption(f"1 'day' = {DAY_SECONDS:g} s  (set REMIND_DAY_SECONDS in .env)")

# if "tutor" not in st.session_state or st.session_state.get("sched") != sched:
#     q_path = "data/q_table.json"
#     os.makedirs("data", exist_ok=True)
#     st.session_state.tutor = Tutor(LLM(), store_path="data/memory.json", q_path=q_path, scheduler=sched)
#     st.session_state.sched = sched
#     st.session_state.setdefault("messages", [])
#     st.session_state.setdefault("quiz", None)

# tutor: Tutor = st.session_state.tutor
# llm = tutor.llm
# if llm.offline:
#     st.warning("No GEMINI_API_KEY found - running in offline mode.")

# # ---------------- chat column ----------------
# chat_col, mem_col = st.columns([2, 1])
# with chat_col:
#     for m in st.session_state.messages:
#         with st.chat_message(m["role"]):
#             st.markdown(m["content"])

#     # Agentic step: before the student even asks, check if something is due.
#     due = tutor.due_items()
#     if due and st.session_state.quiz is None:
#         item = due[0]
#         q = tutor.make_quiz(item)
#         st.session_state.quiz = {"item": item, "question": q}
#         msg = f"⏰ **Quick recall check on _{item['topic']}_**\n\n{q}"
#         st.session_state.messages.append({"role": "assistant", "content": msg})
#         st.rerun()

#     placeholder = "Answer the quiz..." if st.session_state.quiz else "Ask anything..."
#     if user := st.chat_input(placeholder):
#         st.session_state.messages.append({"role": "user", "content": user})
#         if st.session_state.quiz:                       # answering a quiz
#             quiz = st.session_state.quiz
#             grade, fb, r, gap = tutor.grade_and_learn(quiz["item"], quiz["question"], user)
#             reply = (f"**{GRADE_NAMES[grade].title()}** - {fb}\n\n"
#                      f"reward = `{r:+.2f}` · next review in **{gap} day(s)**")
#             st.session_state.quiz = None
#         else:                                            # normal tutoring turn
#             system = prompts.SOCRATIC if mode == "Socratic" else prompts.DIRECT
#             reply = llm.chat(st.session_state.messages[-12:], system=system)
#             item = tutor.remember(user, reply)
#             reply += f"\n\n_🧠 saved **{item['topic']}** - I'll quiz you in {GAPS[item['gap_action']]} day(s)._"
#         st.session_state.messages.append({"role": "assistant", "content": reply})
#         st.rerun()

# # ---------------- memory column ----------------
# with mem_col:
#     st.subheader("What I remember about you")
#     import time
#     for it in sorted(tutor.items, key=lambda i: i["next_due"]):
#         mins = (it["next_due"] - time.time()) / DAY_SECONDS
#         st.markdown(f"**{it['topic']}** · streak {it['streak']} · "
#                     f"{'due now' if mins <= 0 else f'due in {mins:.1f} d'}")
#     if st.button("Save & reset chat"):
#         tutor.save()
#         st.session_state.messages = []
#         st.rerun()

"""Re-Mind v2 - run with:  streamlit run app/streamlit_app.py

Tip: put REMIND_DAY_SECONDS=60 in .env so that "1 day" = 1 minute during demos.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st

from remind import prompts
from remind.llm import LLM
from remind.tutor import Tutor, DAY_SECONDS
from remind.env import GAPS
from remind.memory_model import GRADE_NAMES

st.set_page_config(page_title="Re-Mind", page_icon="🧠", layout="wide")

st.markdown('\n<style>\n:root {color-scheme:light;}\n.stApp {background: radial-gradient(ellipse at 12% 12%, #b4a9ff 0, transparent 48%), radial-gradient(ellipse at 90% 78%, #ffc18b 0, transparent 48%), linear-gradient(135deg,#e1e4ff,#F0EEE9 55%,#f8e0cb); color:#171735;}\n[data-testid="stHeader"] {background:transparent;}\n[data-testid="stSidebar"] {background:rgba(255,255,255,.30); backdrop-filter:blur(28px) saturate(160%); border-right:1px solid rgba(255,255,255,.8); box-shadow:8px 0 40px #0000660b;}\n[data-testid="stSidebar"] * {color:#171735;}\n.block-container {max-width:900px; padding-top:4rem; padding-bottom:7rem;}\n.stApp h1,.stApp h2,.stApp h3,.stApp p,.stApp label {color:#171735;}\n.rm-brand {font-size:14px; font-weight:750; letter-spacing:.12em; color:#000066; margin-bottom:22px;}\n.rm-welcome {text-align:center; padding: min(12vh,100px) 12px 36px;}\n.rm-welcome h1 {font-size:clamp(34px,5vw,58px); letter-spacing:-.055em; color:#000066; margin:0;}\n.rm-welcome p {font-size:17px; color:#53516d;}\n[data-testid="stChatMessage"] {background:rgba(255,255,255,.48); backdrop-filter:blur(24px) saturate(160%); border:1px solid rgba(255,255,255,.9); border-radius:24px; padding:18px 22px; box-shadow:0 8px 32px #0000660b; animation:appear .24s ease-out;}\n[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {background:linear-gradient(135deg,rgba(215,210,255,.85),rgba(255,255,255,.5)); margin-left:clamp(0px,8vw,90px);}\n[data-testid="stChatMessageAvatarAssistant"] {background:#000066;color:white;}\n[data-testid="stChatMessageAvatarUser"] {background:#7F5539;color:white;}\n[data-testid="stBottom"], [data-testid="stBottomBlockContainer"] {background:transparent !important;}\n[data-testid="stChatInput"] {background:rgba(255,255,255,.65) !important; backdrop-filter:blur(30px) saturate(180%); border:1px solid white !important; border-radius:30px !important; box-shadow:0 12px 45px #00006625, inset 0 1px 0 white; padding:8px 12px;}\n[data-testid="stChatInput"] [data-baseweb="textarea"], [data-testid="stChatInput"] textarea {background:transparent !important; color:#171735 !important; border:0 !important;}\n[data-testid="stChatInput"] textarea::placeholder {color:#625e79 !important;}\n[data-testid="stChatInputSubmitButton"] {background:#000066 !important; color:white !important; border-radius:50% !important;}\n[data-testid="stChatInput"]:focus-within {box-shadow:0 0 0 3px #7664ff55,0 12px 45px #00006625;}\n.stButton button {background:rgba(255,255,255,.55); border:1px solid white; border-radius:14px; color:#000066;}\nbutton {transition:transform .16s ease, box-shadow .16s ease, background .16s ease !important;}\nbutton:hover {box-shadow:0 4px 14px #00006620;}\nbutton:active {transform:scale(.96);}\n[data-testid="stExpander"] {background:rgba(255,255,255,.35); border:1px solid #ffffffb0; border-radius:16px;}\n@keyframes appear {from {opacity:0; transform:translateY(7px)} to {opacity:1; transform:translateY(0)}}\n@media(prefers-reduced-motion:reduce){* {animation:none !important; transition:none !important;}}\n</style>\n', unsafe_allow_html=True)

with st.sidebar:
    st.title("🧠 Re-Mind")
    mode = st.radio("Tutor mode", ["Direct", "Socratic"], horizontal=True)
    sched = st.radio("Scheduler", ["rl", "leitner"], horizontal=True)
    st.caption(f"1 'day' = {DAY_SECONDS:g} s  (set REMIND_DAY_SECONDS in .env)")

if "tutor" not in st.session_state or st.session_state.get("sched") != sched:
    q_path = "data/q_table.json"
    os.makedirs("data", exist_ok=True)
    st.session_state.tutor = Tutor(LLM(), store_path="data/memory.json", q_path=q_path, scheduler=sched)
    st.session_state.sched = sched
    st.session_state.setdefault("messages", [])
    st.session_state.setdefault("quiz", None)

tutor: Tutor = st.session_state.tutor
llm = tutor.llm
if llm.offline:
    st.warning("No GEMINI_API_KEY found - running in offline mode.")

# ---------------- memory column ----------------
with st.sidebar:
    st.divider()
    st.subheader("Your memory")
    import time
    for it in sorted(tutor.items, key=lambda i: i["next_due"]):
        mins = (it["next_due"] - time.time()) / DAY_SECONDS
        st.markdown(f"**{it['topic']}** · streak {it['streak']} · "
                    f"{'due now' if mins <= 0 else f'due in {mins:.1f} d'}")
    if st.button("Save & reset chat"):
        tutor.save()
        st.session_state.messages = []
        st.rerun()


st.markdown('<div class="rm-brand">RE-MIND / YOUR AI TUTOR</div>', unsafe_allow_html=True)
if not st.session_state.messages:
    st.markdown('<div class="rm-welcome"><h1>What are we learning today?</h1><p>Ask a question. Explore an idea. Make it stick.</p></div>', unsafe_allow_html=True)

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

# Agentic step: before the student even asks, check if something is due.
due = tutor.due_items()
if due and st.session_state.quiz is None:
    item = due[0]
    q = tutor.make_quiz(item)
    st.session_state.quiz = {"item": item, "question": q}
    msg = f"⏰ **Quick recall check on _{item['topic']}_**\n\n{q}"
    st.session_state.messages.append({"role": "assistant", "content": msg})
    st.rerun()

placeholder = "Answer the quiz..." if st.session_state.quiz else "Ask Re-Mind anything…"
if user := st.chat_input(placeholder):
    st.session_state.messages.append({"role": "user", "content": user})
    if st.session_state.quiz:                       # answering a quiz
        quiz = st.session_state.quiz
        grade, fb, r, gap = tutor.grade_and_learn(quiz["item"], quiz["question"], user)
        reply = (f"**{GRADE_NAMES[grade].title()}** - {fb}\n\n"
                 f"reward = `{r:+.2f}` · next review in **{gap} day(s)**")
        st.session_state.quiz = None
    else:                                            # normal tutoring turn
        system = prompts.SOCRATIC if mode == "Socratic" else prompts.DIRECT
        reply = llm.chat(st.session_state.messages[-12:], system=system)
        item = tutor.remember(user, reply)
        reply += f"\n\n_🧠 saved **{item['topic']}** - I'll quiz you in {GAPS[item['gap_action']]} day(s)._"
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.rerun()


# Presentation-only: scroll to the newest message after a conversation update.
if st.session_state.get("_ui_message_count") != len(st.session_state.messages):
    st.session_state["_ui_message_count"] = len(st.session_state.messages)
    import streamlit.components.v1 as components
    components.html("""<script>
    try {
      const doc = window.parent.document;
      const scroll = () => {
        const messages = doc.querySelectorAll('[data-testid="stChatMessage"]');
        if (messages.length) messages[messages.length-1].scrollIntoView({block:'end',behavior:window.parent.matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});
      };
      setTimeout(scroll, 150); setTimeout(scroll, 450);
    } catch (_) {}
    </script>""", height=0, width=0)
