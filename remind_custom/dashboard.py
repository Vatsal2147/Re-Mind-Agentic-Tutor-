import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import time
import env
import os

from tutor import DAY_SECONDS
from memory_model import FORGOT, HARD, EASY, GRADE_NAMES

def render_q_heatmap(q_table):
    st.subheader("Q-Table Heatmap")

    states = [
        f"Streak {s // 3} | {GRADE_NAMES[s % 3]}"
        for s in range(env.N_STATES)
    ]

    actions = [f"{gap}d" for gap in env.GAPS]

    df = pd.DataFrame(
        q_table,
        index=states,
        columns=actions
    )

    fig = px.imshow(
        df,
        text_auto=".2f",
        color_continuous_scale="Viridis",
        aspect="auto",
        labels={
            "x": "Revision interval",
            "y": "Student state",
            "color": "Q-value"
        }
    )

    fig.update_layout(
        height=650,
        margin=dict(l=10, r=10, t=20, b=10)
    )

    st.plotly_chart(fig, use_container_width=True)
    
def render_q_drift(q_table):
    st.subheader("Agent Personalization")

    if not os.path.exists("q_table.json"):
        st.warning("Pretrained Q-table not found.")
        return

    with open("q_table.json", "r") as f:
        pretrained = json.load(f)["q"]

    original = pd.DataFrame(pretrained)
    current = pd.DataFrame(q_table)

    drift = current - original

    changed = (drift.abs() > 1e-9).sum().sum()

    st.metric("Modified Q-values", f"{changed}/108")

    drift.index = [
        f"Streak {s // 3} | {GRADE_NAMES[s % 3]}"
        for s in range(env.N_STATES)
    ]

    drift.columns = [f"{gap}d" for gap in env.GAPS]

    fig = px.imshow(
        drift,
        text_auto=".3f",
        color_continuous_scale="RdBu",
        color_continuous_midpoint=0,
        aspect="auto",
        labels={
            "x": "Revision interval",
            "y": "Student state",
            "color": "Change in Q-value"
        }
    )

    fig.update_layout(height=650)

    st.plotly_chart(fig, use_container_width=True)
    
def build_history(items):
    records = []

    for item in items:
        for review in item["history"]:
            records.append({
                "topic": item["topic"],
                "timestamp": review["t"],
                "grade": review["grade"],
                "reward": review["reward"],
                "gap_days": review["gap_days"]
            })

    df = pd.DataFrame(records)

    if not df.empty:
        df = df.sort_values("timestamp").reset_index(drop=True)
        df["grade_name"] = df["grade"].map(
            dict(enumerate(GRADE_NAMES))
        )

    return df
def render_overview(tutor, df):
    st.subheader("Learning Overview")

    total = len(tutor.items)
    reviews = len(df)
    overdue = len(tutor.due_items())

    recall = (
        f"{(df['grade'] != FORGOT).mean() * 100:.1f}%"
        if reviews > 0
        else "N/A"
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Concepts Studied", total)
    c2.metric("Recall Success", recall)
    c3.metric("Assessments", reviews)
    c4.metric("Overdue Revisions", overdue)
    
def render_grade_distribution(df):
    st.subheader("Grade Distribution")

    if df.empty:
        st.info("Complete a recall quiz to unlock this chart.")
        return

    counts = (
        df["grade_name"]
        .value_counts()
        .rename_axis("Grade")
        .reset_index(name="Count")
    )

    fig = px.pie(
        counts,
        names="Grade",
        values="Count",
        hole=0.6,
        color="Grade",
        color_discrete_map={
            "Easy": "#10b981",
            "Hard": "#f59e0b",
            "Forgot": "#ef4444"
        }
    )

    st.plotly_chart(fig, use_container_width=True)
    
def render_weak_concepts(df):
    st.subheader("Concept Performance")

    if df.empty:
        st.info("Not enough assessment data yet.")
        return

    stats = df.groupby("topic").agg(
        reviews=("grade", "count"),
        recall_rate=(
            "grade",
            lambda x: (x != FORGOT).mean() * 100
        )
    ).reset_index()

    stats = stats.sort_values("recall_rate")

    fig = px.bar(
        stats,
        x="recall_rate",
        y="topic",
        orientation="h",
        color="recall_rate",
        color_continuous_scale="RdYlGn",
        range_color=[0, 100],
        hover_data=["reviews"],
        labels={
            "recall_rate": "Recall success (%)",
            "topic": "Concept"
        }
    )

    fig.update_xaxes(range=[0, 100])
    fig.update_yaxes(autorange="reversed")

    st.plotly_chart(fig, use_container_width=True)

def render_dashboard(tutor):
    st.title("Learning Analytics")
    st.caption("Understand your learning and your agent's evolution")

    items = tutor.items
    q_table = tutor.agent.q

    df = build_history(items)

    render_overview(tutor, df)

    tab1, tab2, tab3 = st.tabs([
        "Student Performance",
        "Q-Table",
        "Q-Table Evolution"
    ])

    with tab1:
        render_grade_distribution(df)
        render_weak_concepts(df)

    with tab2:
        render_q_heatmap(q_table)

    with tab3:
        render_q_drift(q_table)
    
