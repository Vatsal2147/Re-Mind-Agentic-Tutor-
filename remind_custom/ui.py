import streamlit as st


def apply_theme():
    st.markdown('''
<style>
:root {
  --glass: rgba(220,235,255,.065);
  --edge: rgba(210,230,255,.15);
  --blue: #0a84ff;
}
.stApp {
  background: radial-gradient(ellipse at 85% 8%, #183d56 0%, transparent 48%),
              radial-gradient(ellipse at 15% 85%, #132b38 0%, transparent 42%), #080b10;
  background-attachment: fixed;
  color: #f1f5f9;
}
.block-container { max-width: 1250px; padding-top: 2.5rem; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stSidebar"] {
  background: rgba(12,19,28,.65);
  backdrop-filter: blur(28px); -webkit-backdrop-filter: blur(28px);
  border-right: 1px solid var(--edge);
}
h1 { font-size: 2.15rem !important; letter-spacing: -.045em; }
[data-testid="stChatMessage"] {
  background: linear-gradient(135deg, rgba(230,245,255,.095), rgba(230,245,255,.025));
  border: 1px solid var(--edge); border-radius: 20px;
  backdrop-filter: blur(22px); -webkit-backdrop-filter: blur(22px);
  padding: 1rem; box-shadow: 0 8px 24px rgba(0,0,0,.12);
  animation: enter .28s ease-out both;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
  background: linear-gradient(135deg, rgba(10,132,255,.18), rgba(125,211,252,.055));
  border-color: rgba(125,211,252,.22);
}
/* Keep native bottom layout. Only one visible composer shell. */
[data-testid="stBottom"] { background: #080b10; }
[data-testid="stBottomBlockContainer"] { background: transparent; }
[data-testid="stChatInput"] {
  background: transparent !important; border: 0 !important;
  box-shadow: none !important; padding: 0 !important;
}
[data-testid="stChatInput"] [data-baseweb="textarea"] {
  background: rgba(27,40,54,.88) !important;
  border: 1px solid rgba(185,223,255,.26) !important;
  border-radius: 22px !important;
  box-shadow: inset 0 1px 0 rgba(255,255,255,.07);
  transition: border-color .2s, box-shadow .2s;
}
[data-testid="stChatInput"] [data-baseweb="textarea"]:focus-within {
  border-color: #7dd3fc !important;
  box-shadow: 0 0 16px rgba(10,132,255,.16);
}
[data-testid="stChatInput"] textarea { background: transparent !important; color: #f1f5f9 !important; }
[data-testid="stChatInput"] textarea::placeholder { color: #a1afbf; }
[data-testid="stChatInputSubmitButton"] {
  background: #0a84ff !important; color: white !important;
  border-radius: 50% !important; transition: background .2s;
}
[data-testid="stChatInputSubmitButton"]:hover:not(:disabled) { background: #2997ff !important; }
[data-testid="stChatInputSubmitButton"]:disabled { opacity: .45; }
[data-testid="stMetric"], [data-testid="stExpander"] {
  background: var(--glass); border: 1px solid var(--edge); border-radius: 18px;
  backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
}
[data-testid="stMetric"] { padding: 16px; }
.stButton > button { border-radius: 12px; transition: background .2s, border-color .2s; }
.stButton > button:hover { border-color: #7dd3fc; }
@keyframes enter { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: translateY(0); } }
@media (prefers-reduced-motion: reduce) { [data-testid="stChatMessage"] { animation: none; } }
</style>
''', unsafe_allow_html=True)
