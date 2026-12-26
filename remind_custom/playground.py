"""Isolated, reversible RL tutorial. No LLM, tutor or disk writes."""
import copy
import streamlit as st
import plotly.graph_objects as go
import env
from qlearning import QLearningAgent

KEY = 'remind_playground_v2'
GRADES = ('Forgot', 'Hard', 'Easy')
STEPS = ('Learn', 'Extract', 'Schedule', 'Recall', 'Grade', 'Update')


def new_session():
    agent = QLearningAgent(env.N_STATES, env.N_ACTIONS, alpha=.1, gamma=.95,
                           epsilon=0., seed=42)
    return dict(agent=agent, state=env.state_id(0, 0), streak=0, action=None,
                round=0, trace=None, question='What is reinforcement learning?',
                response='An agent learns a policy by interacting with an environment and receiving rewards.',
                topic='Reinforcement learning', fact='Learning a policy through interaction and reward feedback.',
                answer='An agent learns through rewards and penalties.', grade=2)


def advance(data, step):
    """Return an independent snapshot; never mutate an earlier step."""
    d = copy.deepcopy(data)
    agent = d['agent']
    if step == 1 or step == 5:
        d['action'] = (d['trace']['next_action'] if step == 5 and d['trace'] and 'next_action' in d['trace'] else agent.act(d['state'], greedy=True))
        d['trace'] = None
    elif step == 4:
        s, a, grade = d['state'], d['action'], d['grade']
        elapsed = env.GAPS[a]
        reward = env.reward('proven_days', elapsed, grade)
        streak = 0 if grade == 0 else d['streak'] + 1
        nxt = env.state_id(streak, grade)
        old = agent.q[s][a]
        future = max(agent.q[nxt])
        agent.update(s, a, reward, nxt, done=False)
        d['trace'] = dict(s=s, a=a, next=nxt, old=old, future=future,
                          reward=reward, new=agent.q[s][a], elapsed=elapsed,
                          old_streak=d['streak'], grade=grade,
                          next_action=agent.act(nxt, greedy=True))
        d.update(state=nxt, streak=streak, round=d['round']+1)
    return d


def explain_transition(streak, state, grade):
    next_streak = 0 if grade == 0 else streak + 1
    nxt = env.state_id(next_streak, grade)
    with st.container(border=True):
        st.markdown('**Why does the state change?**')
        before, after = st.columns(2)
        before.metric('Before assessment', f'S{state}')
        before.caption(f'Streak {streak} · Grade {state % 3} ({GRADES[state % 3]})')
        after.metric('After assessment', f'S{nxt}')
        after.caption(f'Streak {next_streak} · Grade {grade} ({GRADES[grade]})')
        st.write('Forgetting resets the streak to zero.' if grade == 0 else 'Successful recall increases the streak by one.')
        st.latex(r's=\min(\mathrm{streak},5)\times3+\mathrm{grade}')
        st.latex(f'\\min({streak},5)\\times3+{state % 3}={state}\\quad\\longrightarrow\\quad\\min({next_streak},5)\\times3+{grade}={nxt}')
        st.caption('Forgot = 0 · Hard = 1 · Easy = 2. The encoded streak is capped at 5. For a new concept, grade 0 is an initial placeholder.')


def explain_choice(agent, state, action):
    row = agent.q[state]
    best = max(row)
    tied = [i for i, v in enumerate(row) if v == best]
    with st.container(border=True):
        st.markdown(f'**How the agent chooses an interval from S{state}**')
        st.write('Each column is an available action. The agent compares only this row and chooses an action with the largest Q-value.')
        fig = go.Figure(go.Bar(x=[f'{g}d' for g in env.GAPS], y=row,
            marker_color=['#38bdf8' if i == action else '#64748b' for i in range(len(row))],
            text=[f'{v:.3f}' + (' ✓' if i == action else '') for i,v in enumerate(row)],
            textposition='outside', cliponaxis=False))
        lo, hi = min(0., min(row)), max(0., max(row))
        pad = max(.15, (hi-lo)*.25)
        fig.update_layout(height=205, margin=dict(l=5,r=5,t=25,b=5),
            yaxis=dict(range=[lo-pad,hi+pad],title='Q-value'),
            paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})
        st.metric('Selected interval', f'{env.GAPS[action]} days')
        if len(tied)>1:
            st.info('Maximum Q-value is tied across '+', '.join(f'{env.GAPS[i]}d' for i in tied)+'. The agent randomly breaks the tie. Zero values do not imply a known optimal interval.')
        else:
            st.success(f'{env.GAPS[action]} days has the highest Q-value ({best:.3f}). This is exploitation.')
        st.caption('Greedy beginner mode: epsilon exploration is disabled; random tie-breaking is not epsilon exploration.')


def heatmap(d):
    q = d['agent'].q
    limit = max(1., max(abs(v) for row in q for v in row))
    fig = go.Figure(go.Heatmap(z=q, x=list(range(len(env.GAPS))),
        y=list(range(env.N_STATES)), zmin=-limit, zmax=limit,
        colorscale=[[0,'#b45353'],[.5,'#243346'],[1,'#22b8cf']],
        text=[[f'{v:.2f}' for v in row] for row in q], texttemplate='%{text}',
        hovertemplate='State %{y}, action %{x}<br>Q = %{z:.4f}<extra></extra>',
        colorbar=dict(title='Q')))
    fig.add_shape(type='rect', x0=-.5, x1=len(env.GAPS)-.5,
                  y0=d['state']-.5, y1=d['state']+.5,
                  line=dict(color='#7dd3fc', width=1.5))
    t = d['trace']
    if t:
        fig.add_shape(type='rect', x0=t['a']-.5,x1=t['a']+.5,
                      y0=t['s']-.5,y1=t['s']+.5,line=dict(color='#fbbf24',width=3))
    elif d['action'] is not None:
        fig.add_shape(type='rect', x0=d['action']-.5,x1=d['action']+.5,
                      y0=d['state']-.5,y1=d['state']+.5,line=dict(color='#7dd3fc',width=3))
    fig.update_xaxes(tickmode='array',tickvals=list(range(len(env.GAPS))),
                     ticktext=[f'{g}d' for g in env.GAPS],side='top',title='Revision interval')
    fig.update_yaxes(tickmode='array',tickvals=list(range(env.N_STATES)),
                     ticktext=[f'S{s}' for s in range(env.N_STATES)],autorange='reversed')
    fig.update_layout(height=570,margin=dict(l=10,r=10,t=55,b=10),
                      paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})


def render_playground():
    if KEY not in st.session_state:
        st.session_state[KEY] = dict(history=[(0,new_session())], cursor=0)
    session = st.session_state[KEY]
    cursor = session['cursor']
    step, snapshot = session['history'][cursor]
    d = copy.deepcopy(snapshot)
    st.markdown('''<style>
    @keyframes rmPlayEnter {from {opacity:0;transform:translateY(5px)} to {opacity:1;transform:translateY(0)}}
    .rm-play-intro {animation:rmPlayEnter .25s ease-out; padding:1.2rem; border:1px solid #7dd3fc40;
    border-radius:18px; background:linear-gradient(120deg,#0ea5e91a,#64748b12); margin-bottom:1rem}
    @media(prefers-reduced-motion:reduce){.rm-play-intro{animation:none}}
    </style><div class="rm-play-intro"><small>RE:MIND / INTERACTIVE LAB</small><h2>Behind the intelligence</h2>
    Learn how a revision decision becomes experience, and how experience changes the agent.</div>''',unsafe_allow_html=True)
    st.caption('Sandbox only · Synthetic teaching and grading · Real RL calculations · No saved student data')
    if st.button('Reset playground',key='rm_play_reset'):
        del st.session_state[KEY]
        st.rerun()
    st.progress((step+1)/len(STEPS),text=f'Step {step+1} of 6 · {STEPS[step]} · {d["round"]} completed updates')
    left,right=st.columns([1,1],gap='large')
    # Widget keys include cursor so each historical snapshot has independent inputs.
    prefix=f'rm_play_{cursor}_'
    with left:
        if step == 0:
            st.subheader('1 · Learn something')
            st.write('The language model is the teacher. The reinforcement learning agent is the revision scheduler. They do different jobs.')
            d['question'] = 'What is reinforcement learning?'
            st.caption('Example student message · Read-only')
            st.markdown('**What is reinforcement learning?**')
            st.caption('Follow this fixed example through the learning pipeline.')
        elif step == 1:
            st.subheader('2 · Turn a conversation into memory')
            st.write('Concept extraction means reducing a conversation to a topic and a fact that can be tested later.')
            st.caption('Your message: '+d['question'])
            with st.container(border=True):
                st.caption('Simulated assistant response')
                st.write(d['response'])
            with st.container(border=True):
                st.caption('Extracted topic')
                st.markdown('**' + d['topic'] + '**')
                st.caption('Extracted fact')
                st.write(d['fact'])
            st.caption('Fixed example outputs · Read-only')
            st.info('A state summarizes the learning situation. Here it combines the successful recall streak and the most recent grade. New concepts start at S0, using Forgot as an initial placeholder, not an actual failed assessment.')
        elif step == 2:
            st.subheader('3 · Choose when to revise')
            st.write('An action is a choice the agent can make. Our actions are the six allowed revision intervals.')
            st.write('A Q-value estimates the total discounted future reward of taking an action in a state. It is not a probability or a number of days.')
            explain_choice(d['agent'], d['state'], d['action'])
        elif step == 3:
            st.subheader('4 · Fast-forward and recall')
            st.metric('Simulated elapsed time',f'{env.GAPS[d["action"]]} days')
            st.write(f'Explain the essential idea of {d["topic"]} in your own words.')
            d['answer']=st.text_area('Your recall answer',d['answer'],key=prefix+'answer')
            st.caption('No real waiting or LLM call. The elapsed time equals the chosen interval in this demo.')
        elif step == 4:
            st.subheader('5 · Convert feedback into a reward')
            st.write('In the real tutor the LLM grades the answer. Here you play the examiner; the text is not automatically graded.')
            st.caption('Reference fact: '+d['fact'])
            st.write('Student answer: '+d['answer'])
            d['grade']=st.radio('Simulated recall grade',list(range(3)),index=d['grade'],format_func=lambda g:GRADES[g],key=prefix+'grade')
            st.write(('The essential idea was not recalled.','The essential idea was recalled with difficulty.','The essential idea was recalled correctly.')[d['grade']])
            explain_transition(d['streak'], d['state'], d['grade'])
            elapsed=env.GAPS[d['action']]
            r=env.reward('proven_days',elapsed,d['grade'])
            st.metric('Immediate reward',f'{r:+.2f}')
            st.write('Reward is a numerical training signal, not the student’s grade. Successful recall earns elapsed days minus one; forgetting earns minus twice elapsed days minus one. Hard and Easy both count as successful recall in this reward function.')
        else:
            t=d['trace']
            st.subheader('6 · Update the Q-table')
            st.write('The Q-table is a grid of estimates: one row per state and one column per action. Only the cell for the previous state and action is updated.')
            st.metric(f'Q[{t["s"]}][{t["a"]}]',f'{t["new"]:.4f}',delta=f'{t["new"]-t["old"]:+.4f}')
            st.write(f'State transition: S{t["s"]} → S{t["next"]}. The next scheduling decision uses the new state.')
            st.write('The agent moves its old estimate toward the immediate reward plus the discounted best future estimate. A zero change is possible if these estimates already agree.')
            with st.expander('Understand the mathematics'):
                st.latex(r'Q(s,a)\leftarrow Q(s,a)+\alpha[r+\gamma\max_{a\prime}Q(s\prime,a\prime)-Q(s,a)]')
                st.latex(f'{t["old"]:.4f}+0.1[{t["reward"]:.4f}+0.95({t["future"]:.4f})-({t["old"]:.4f})]={t["new"]:.4f}')
                st.write('Learning rate α = 0.1 controls the size of the adjustment. Discount factor γ = 0.95 weights future rewards.')
            if 'next_action' in t:
                st.write('The update belongs to the old state and action. Now the agent reads the new state row, after the update, to schedule the next review.')
                explain_choice(d['agent'], d['state'], t['next_action'])
            st.caption('Continue to schedule another review of the same concept. A few updates do not establish an optimal policy.')
        back,forward=st.columns(2)
        with back:
            go_back=st.button('← Back',disabled=cursor==0,key='rm_play_back',use_container_width=True)
        with forward:
            labels=['Simulate response','Save & schedule','Fast-forward','Submit answer','Apply Q-update','Next revision']
            valid=(True if step==0 else bool(d['topic'].strip() and d['fact'].strip() and d['response'].strip()) if step==1 else bool(d['answer'].strip()) if step==3 else True)
            go_next=st.button(labels[step]+' →',disabled=not valid,key='rm_play_next',type='primary',use_container_width=True)
        if go_back:
            session['cursor']-=1
            st.rerun()
        if go_next:
            # Branch from the visible snapshot. Discard later snapshots and widget values.
            session['history']=session['history'][:cursor]+[(step,copy.deepcopy(d)),(2 if step==5 else step+1,advance(d,step))]
            for key in list(st.session_state.keys()):
                if key.startswith('rm_play_'):
                    parts=key.split('_',3)
                    if len(parts)>3 and parts[2].isdigit() and int(parts[2])>cursor:
                        del st.session_state[key]
            session['cursor']+=1
            st.rerun()
    with right:
        st.subheader('Live Q-table')
        st.caption('Starts entirely at zero. Cyan outline: current state / selected action. Gold: last updated cell.')
        heatmap(d)
        with st.expander('How to read this table'):
            st.write('Rows encode streak and last grade: state = min(streak, 5) × 3 + grade. Grades are Forgot=0, Hard=1, Easy=2. Some encoded states cannot occur in the normal learning cycle. Columns represent revision intervals. Zero means an initial estimate or a learned value of zero, not necessarily an unvisited cell.')
        st.caption('Back restores an earlier simulation snapshot, including the Q-table and random generator. Moving forward creates a new branch; later history is discarded.')
