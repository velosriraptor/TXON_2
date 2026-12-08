"""Explain Simply screen: beginner-friendly analogies, step-by-step clarity, and follow-up chat."""

from __future__ import annotations

import streamlit as st

from config import DRAGON_NAME, EXPLAIN_SIMPLY_STARTERS
from utils.sessions import get_mode_conversation
from views.shared_chat import (
    execute_mode_turn,
    render_mode_chat_stream,
    render_mode_topbar,
)

MODE_NAME = "Explain Simply"


def render_explain_simply_screen(hero_slot) -> None:
    """Render the dedicated Explain Simply learning space."""
    render_mode_topbar(MODE_NAME)

    with st.container(border=True):
        st.markdown("**Clarity Lab**")
        topic = st.text_input(
            "What concept feels confusing right now?",
            placeholder="e.g., APIs, Quantum Computing, Inflation, Backpropagation...",
            key="es_topic_input",
        )
        b1, b2, b3, b4 = st.columns(4)
        conv = get_mode_conversation(st.session_state, MODE_NAME)
        has_chat = bool(conv["messages"])

        actions = [
            ("Simple Explanation", "simpler", "Explain '{t}' in plain, beginner-friendly language with zero jargon."),
            ("Real-World Analogy", "analogy", "Explain '{t}' using a vivid, memorable real-world analogy."),
            ("Step-by-Step", "steps", "Break down '{t}' into 4 gentle, easy-to-follow steps."),
            ("Everyday Example", "example", "Give an everyday, relatable example of '{t}' in action."),
        ]
        for col, (label, act_id, template) in zip([b1, b2, b3, b4], actions):
            with col:
                if st.button(label, key=f"es_btn_{act_id}", use_container_width=True):
                    target = topic.strip()
                    if target:
                        prompt = template.format(t=target)
                    elif has_chat:
                        prompt = (
                            f"Using the topic we were just discussing, give me a {label.lower()}."
                        )
                    else:
                        prompt = ""
                    if prompt:
                        st.session_state["pending_prompt"] = {
                            "mode": MODE_NAME,
                            "action_id": act_id,
                            "prompt": prompt,
                        }
                        st.rerun()
                    else:
                        st.session_state["last_error"] = "Enter a topic above or pick a starter below."

    if not conv["messages"]:
        st.markdown("**Curiosity sparks to try:**")
        s_cols = st.columns(2)
        for idx, starter_q in enumerate(EXPLAIN_SIMPLY_STARTERS):
            with s_cols[idx % 2]:
                if st.button(starter_q, key=f"es_starter_{idx}", use_container_width=True):
                    st.session_state["pending_prompt"] = {
                        "mode": MODE_NAME,
                        "action_id": None,
                        "prompt": starter_q,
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
        f"Ask {DRAGON_NAME} a follow-up in Explain Simply...",
        key="es_chat_input",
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
