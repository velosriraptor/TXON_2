"""Study Buddy screen: dedicated academic learning workspace."""

from __future__ import annotations

import streamlit as st

from config import DRAGON_NAME, STUDY_BUDDY_SUGGESTIONS
from utils.sessions import get_mode_conversation
from views.shared_chat import (
    execute_mode_turn,
    render_mode_chat_stream,
    render_mode_topbar,
)

MODE_NAME = "Study Buddy"


def render_study_buddy_screen(hero_slot) -> None:
    """Render the dedicated Study Buddy workspace."""
    render_mode_topbar(MODE_NAME)

    with st.container(border=True):
        st.markdown("**Academic Study Toolkit**")
        topic_val = st.text_input(
            "Subject or topic",
            placeholder="e.g., Mitosis, Bayes' Theorem, French Revolution, Big-O Notation...",
            key="sb_topic_input",
        )
        b1, b2, b3 = st.columns(3)
        with b1:
            if st.button("Generate Study Notes", key="sb_notes_btn", use_container_width=True):
                if topic_val.strip():
                    st.session_state["pending_prompt"] = {
                        "mode": MODE_NAME,
                        "action_id": "notes",
                        "prompt": (
                            f"Create structured, memorable study notes on '{topic_val.strip()}', "
                            "including key definitions, core steps, and a quick takeaway."
                        ),
                    }
                    st.rerun()
                else:
                    st.session_state["last_error"] = "Enter a subject or topic above to generate study notes."
        with b2:
            if st.button("Summarize Topic", key="sb_sum_btn", use_container_width=True):
                conv = get_mode_conversation(st.session_state, MODE_NAME)
                if topic_val.strip():
                    prompt = f"Give me a concise, high-yield summary of '{topic_val.strip()}'."
                elif conv["messages"]:
                    prompt = "Please summarize what we have covered so far into clean study bullet points."
                else:
                    prompt = ""
                if prompt:
                    st.session_state["pending_prompt"] = {
                        "mode": MODE_NAME,
                        "action_id": "summarize",
                        "prompt": prompt,
                    }
                    st.rerun()
                else:
                    st.session_state["last_error"] = "Enter a topic above or start chatting to summarize."
        with b3:
            if st.button("Generate Example", key="sb_ex_btn", use_container_width=True):
                conv = get_mode_conversation(st.session_state, MODE_NAME)
                if topic_val.strip():
                    prompt = (
                        f"Give a concrete, step-by-step academic example illustrating '{topic_val.strip()}'."
                    )
                elif conv["messages"]:
                    prompt = "Can you give a concrete example of the concept we just discussed?"
                else:
                    prompt = ""
                if prompt:
                    st.session_state["pending_prompt"] = {
                        "mode": MODE_NAME,
                        "action_id": "example",
                        "prompt": prompt,
                    }
                    st.rerun()
                else:
                    st.session_state["last_error"] = "Enter a topic above or ask a question first."

    conv = get_mode_conversation(st.session_state, MODE_NAME)
    if not conv["messages"]:
        st.markdown("**Suggested academic questions:**")
        s_cols = st.columns(2)
        for idx, item in enumerate(STUDY_BUDDY_SUGGESTIONS):
            with s_cols[idx % 2]:
                if st.button(item["label"], key=f"sb_sug_{idx}", use_container_width=True):
                    st.session_state["pending_prompt"] = {
                        "mode": MODE_NAME,
                        "action_id": None,
                        "prompt": item["prompt"],
                    }
                    st.rerun()

    render_mode_chat_stream(MODE_NAME)

    pending = st.session_state.get("pending_prompt")
    if pending and pending.get("mode") == MODE_NAME:
        st.session_state["pending_prompt"] = None
        execute_mode_turn(
            mode_name=MODE_NAME,
            user_text=pending["prompt"],
            hero_slot=hero_slot,
            action_id=pending.get("action_id"),
        )
        st.rerun()

    if st.session_state.get("last_error"):
        st.error(st.session_state["last_error"])

    user_input = st.chat_input(
        f"Ask {DRAGON_NAME} an academic question in Study Buddy...",
        key="sb_chat_input",
    )
    if user_input is not None:
        if not user_input.strip():
            st.session_state["last_error"] = f"Please enter a question for {DRAGON_NAME}."
            st.rerun()
        execute_mode_turn(
            mode_name=MODE_NAME,
            user_text=user_input,
            hero_slot=hero_slot,
        )
        st.rerun()
