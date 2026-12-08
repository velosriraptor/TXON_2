"""Wisp's Treasure Chest screen: view, filter, and remove saved study notes."""

from __future__ import annotations

import streamlit as st

from config import DRAGON_NAME
from utils.treasure import remove_from_treasure_chest


def render_treasure_chest_screen() -> None:
    """Render Wisp's Treasure Chest screen."""
    c1, c2 = st.columns([1.2, 3.8])
    with c1:
        if st.button("← Back to Home", key="tc_back_home", use_container_width=True):
            st.session_state["current_screen"] = "Home"
            st.session_state["dragon_mood"] = "happy"
            st.session_state["dragon_whisper"] = "Welcome back!"
            st.session_state["show_roam_bubble"] = True
            st.rerun()
    with c2:
        st.subheader(f"{DRAGON_NAME}'s Treasure Chest")

    st.caption(
        "Your saved explanations, code walkthroughs, and study notes from this active session."
    )

    treasures = st.session_state["treasure_chest"]
    if not treasures:
        with st.container(border=True):
            st.markdown(f"### {DRAGON_NAME}'s Treasure Chest is empty")
            st.markdown(
                f"Click **Save to {DRAGON_NAME}'s Treasure Chest** beneath any helpful response "
                "in any learning space to store it here for revision."
            )
        return

    available_modes = ["All"] + sorted({t.get("mode", "Study Buddy") for t in treasures})
    selected_filter = st.selectbox(
        "Filter saved notes by learning space",
        options=available_modes,
        key="treasure_filter",
    )
    filtered = (
        treasures
        if selected_filter == "All"
        else [t for t in treasures if t.get("mode") == selected_filter]
    )

    for item in filtered:
        item_id = item["message_id"]
        with st.container(border=True):
            h_col1, h_col2 = st.columns([4, 1])
            with h_col1:
                st.markdown(f"**{item['title']}**")
                st.caption(
                    f"{item.get('mode', 'Study Buddy')} · Saved at {item.get('saved_at', '')}"
                )
            with h_col2:
                if st.button("Remove", key=f"remove_treasure_{item_id}", use_container_width=True):
                    remove_from_treasure_chest(st.session_state, item_id)
                    st.session_state["dragon_whisper"] = (
                        f"Tidied up {DRAGON_NAME}'s Treasure Chest!"
                    )
                    st.session_state["last_feedback"] = "Removed from Wisp's Treasure Chest."
                    st.rerun()
            st.markdown(item["content"])
