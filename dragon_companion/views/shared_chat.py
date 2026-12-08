"""Shared chat turn execution, message rendering, and mode navigation bar."""

from __future__ import annotations

import streamlit as st

from config import ASSETS_DIR, DRAGON_NAME, LEARNING_MODES
from utils.gamification import (
    get_rank_and_progress,
    record_completed_exchange,
    record_treasure_saved,
)
from utils.gemini_client import generate_companion_reply
from utils.sessions import (
    append_mode_message,
    clear_mode_conversation,
    get_mode_conversation,
    save_conversation_snapshot,
)
from utils.treasure import is_message_saved, save_to_treasure_chest
from utils.ui_theme import render_hero_banner_html

AVATAR_PATH = str(ASSETS_DIR / "dragon_avatar.svg")


def update_hero_live(hero_slot, *, mood: str, whisper: str) -> None:
    """Update the hero banner in place during live interactions."""
    progress = get_rank_and_progress(st.session_state["xp"])
    hero_slot.markdown(
        render_hero_banner_html(
            mood=mood,
            whisper=whisper,
            current_screen=st.session_state["current_screen"],
            stars=progress["stars"],
            xp=progress["xp"],
        ),
        unsafe_allow_html=True,
    )


def render_mode_topbar(mode_name: str) -> None:
    """Render Back-to-Modes / Home, mode indicator, Save Chat, and Clear Chat controls."""
    conv = get_mode_conversation(st.session_state, mode_name)
    msg_count = len(conv["messages"])

    c1, c2, c3, c4 = st.columns([1.2, 2.2, 1.1, 1.0])
    with c1:
        if st.button("← Back to Modes", key=f"back_home_{mode_name}", use_container_width=True):
            st.session_state["current_screen"] = "Home"
            st.session_state["dragon_mood"] = "happy"
            st.session_state["dragon_whisper"] = "Welcome back!"
            st.session_state["show_roam_bubble"] = True
            st.rerun()
    with c2:
        st.caption(
            f"**{mode_name}** · Session ID: `{conv['conversation_id']}` · {msg_count} messages"
        )
    with c3:
        if st.button(
            "Save Session",
            key=f"save_conv_{mode_name}",
            disabled=msg_count == 0,
            use_container_width=True,
            help="Save this conversation to revisit later",
        ):
            if save_conversation_snapshot(st.session_state, conv):
                st.session_state["last_feedback"] = f"Saved {mode_name} conversation to history!"
            st.rerun()
    with c4:
        if st.button(
            "Clear Chat",
            key=f"clear_mode_{mode_name}",
            disabled=msg_count == 0,
            use_container_width=True,
        ):
            clear_mode_conversation(st.session_state, mode_name)
            st.session_state["last_error"] = None
            st.session_state["last_feedback"] = f"Cleared {mode_name} conversation."
            st.rerun()


def execute_mode_turn(
    *,
    mode_name: str,
    user_text: str,
    hero_slot,
    action_id: str | None = None,
    display_text: str | None = None,
) -> None:
    """Send a turn to Gemini using ``mode_name``'s isolated conversation history."""
    cleaned = user_text.strip()
    if not cleaned:
        st.session_state["last_error"] = f"Please enter a question or topic for {DRAGON_NAME}."
        return

    st.session_state["last_error"] = None
    st.session_state["last_feedback"] = None
    conv = get_mode_conversation(st.session_state, mode_name)

    shown_text = (display_text or cleaned).strip()
    append_mode_message(st.session_state, mode_name, "user", shown_text)

    with st.chat_message("user", avatar=":material/person:"):
        st.markdown(shown_text)

    # Trigger Thinking state in hero + roaming dragon immediately
    st.session_state["dragon_mood"] = "thinking"
    st.session_state["dragon_whisper"] = "Hmm, let me think..."
    update_hero_live(hero_slot, mood="thinking", whisper="Hmm, let me think...")

    api_history = list(conv["messages"][:-1]) + [
        {"role": "user", "content": cleaned, "mode": mode_name}
    ]
    with st.chat_message("assistant", avatar=AVATAR_PATH):
        with st.spinner(f"{DRAGON_NAME} is thinking..."):
            reply = generate_companion_reply(
                api_history,
                mode=mode_name,
                pending_quiz=False,
                model=st.session_state["selected_model"],
            )

    if not reply.ok:
        conv["messages"].pop()
        st.session_state["dragon_mood"] = "surprised"
        st.session_state["dragon_whisper"] = "Oops! Check the note below."
        st.session_state["show_roam_bubble"] = True
        st.session_state["last_error"] = reply.error_message
        return

    append_mode_message(st.session_state, mode_name, "assistant", reply.text)

    xp_result = record_completed_exchange(
        st.session_state,
        mode=mode_name,
        action_id=action_id,
    )

    if xp_result["earned_star"] or xp_result["newly_unlocked"]:
        st.session_state["dragon_mood"] = "excited"
        st.session_state["show_roam_bubble"] = True
        if xp_result["newly_unlocked"]:
            titles = ", ".join(a.title for a in xp_result["newly_unlocked"])
            st.session_state["dragon_whisper"] = f"Yay! Unlocked {titles}!"
            st.session_state["last_feedback"] = f"Unlocked {titles} (+{xp_result['xp_gained']} XP)"
        else:
            st.session_state["dragon_whisper"] = "Yay! We did it! New star earned!"
            st.session_state["last_feedback"] = "New Starlight Star earned!"
    else:
        st.session_state["dragon_mood"] = "happy"
        st.session_state["dragon_whisper"] = "You're doing great!"
        st.session_state["show_roam_bubble"] = True


def render_mode_chat_stream(mode_name: str) -> None:
    """Render the welcome banner (when empty) or conversation messages for ``mode_name``."""
    conv = get_mode_conversation(st.session_state, mode_name)
    messages = conv["messages"]
    cfg = LEARNING_MODES[mode_name]

    if not messages:
        with st.container(border=True):
            st.markdown(f"#### {cfg.name}")
            st.markdown(cfg.welcome_message)
        return

    for msg in messages:
        role = msg["role"]
        avatar = ":material/person:" if role == "user" else AVATAR_PATH
        with st.chat_message(role, avatar=avatar):
            st.markdown(msg["content"])
            meta = [p for p in [msg.get("mode"), msg.get("timestamp")] if p]
            if meta:
                st.caption(" · ".join(meta))

            if role == "assistant":
                msg_id = msg["id"]
                saved = is_message_saved(st.session_state, msg_id)
                label = (
                    f"Saved in {DRAGON_NAME}'s Treasure Chest"
                    if saved
                    else f"Save to {DRAGON_NAME}'s Treasure Chest"
                )
                if st.button(label, key=f"save_{mode_name}_{msg_id}", disabled=saved):
                    added = save_to_treasure_chest(
                        st.session_state,
                        message_id=msg_id,
                        content=msg["content"],
                        mode=msg.get("mode", mode_name),
                    )
                    if added:
                        newly = record_treasure_saved(st.session_state, msg_id)
                        st.session_state["dragon_mood"] = "excited"
                        if newly:
                            st.session_state["dragon_whisper"] = (
                                f"Saved to {DRAGON_NAME}'s Treasure Chest! Unlocked Hoard Starter."
                            )
                            st.session_state["last_feedback"] = "Saved to Treasure Chest! Unlocked Hoard Starter."
                        else:
                            st.session_state["dragon_whisper"] = (
                                f"{DRAGON_NAME} tucked that study note into {DRAGON_NAME}'s Treasure Chest!"
                            )
                            st.session_state["last_feedback"] = "Saved to Wisp's Treasure Chest."
                    st.rerun()
