"""Home Screen: Wisp's Learning World dashboard with four independent mode cards."""

from __future__ import annotations

import streamlit as st

from config import DRAGON_NAME, LEARNING_MODES
from utils.prompts import build_welcome_message
from utils.sessions import (
    get_mode_conversation,
    load_saved_conversation,
    request_mode_navigation,
)
from utils.ui_theme import render_mode_card_html


def render_home_screen() -> None:
    """Render Wisp's Learning World home dashboard."""
    with st.container(border=True):
        st.markdown(f"### Welcome to {DRAGON_NAME}'s Learning World")
        st.markdown(build_welcome_message())

    st.markdown("#### Choose a Learning Space")
    mode_names = list(LEARNING_MODES.keys())
    cols = st.columns(2)
    for idx, mode_name in enumerate(mode_names):
        conv = get_mode_conversation(st.session_state, mode_name)
        with cols[idx % 2]:
            st.markdown(
                render_mode_card_html(mode_name, len(conv["messages"])),
                unsafe_allow_html=True,
            )
            btn_label = (
                f"Resume {mode_name}"
                if conv["messages"]
                else f"Open {mode_name}"
            )
            if st.button(
                btn_label,
                key=f"home_enter_{mode_name}",
                use_container_width=True,
                type="primary",
            ):
                request_mode_navigation(st.session_state, mode_name)
                st.rerun()

    saved_convs = st.session_state.get("saved_conversations", [])
    if saved_convs:
        st.divider()
        st.markdown("#### Saved Conversations in This Session")
        for conv in saved_convs[:5]:
            c1, c2 = st.columns([4, 1])
            with c1:
                st.markdown(
                    f"**{conv['title']}**  \n"
                    f"<small>{conv['mode']} · {len(conv['messages'])} messages · "
                    f"Last active {conv['last_activity']}</small>",
                    unsafe_allow_html=True,
                )
            with c2:
                if st.button(
                    "Reopen",
                    key=f"home_reopen_{conv['conversation_id']}",
                    use_container_width=True,
                ):
                    load_saved_conversation(st.session_state, conv["conversation_id"])
                    st.rerun()
