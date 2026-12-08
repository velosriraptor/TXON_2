"""Wisp AI — Living Dragon Companion & Multi-Space Study Application."""

from __future__ import annotations

import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) in sys.path:
    sys.path.remove(str(APP_DIR))
sys.path.insert(0, str(APP_DIR))

import streamlit as st

from config import (
    APP_BRAND,
    APP_TITLE,
    ASSETS_DIR,
    DRAGON_NAME,
    FALLBACK_GEMINI_MODELS,
    LEARNING_MODES,
    resolve_gemini_api_key,
)
from utils.dragon_animator import inject_roaming_wisp
from utils.gamification import ACHIEVEMENTS, get_rank_and_progress
from utils.memory import init_session_state
from utils.sessions import (
    continue_existing_conversation,
    get_mode_conversation,
    get_total_session_counts,
    load_saved_conversation,
    request_mode_navigation,
    save_and_switch_conversation,
    start_fresh_conversation,
)
from utils.study_tools import (
    configure_timer,
    export_conversation_markdown,
    format_mmss,
    pause_timer,
    reset_timer,
    start_timer,
    sync_timer,
)
from utils.ui_theme import get_custom_css, get_prop_for_screen, render_hero_banner_html
from views.coding_companion import render_coding_companion_screen
from views.explain_simply import render_explain_simply_screen
from views.home import render_home_screen
from views.quiz_corner import render_quiz_corner_screen
from views.study_buddy import render_study_buddy_screen
from views.treasure_chest import render_treasure_chest_screen

st.set_page_config(
    page_title=APP_TITLE,
    page_icon=str(ASSETS_DIR / "dragon_avatar.svg"),
    layout="wide",
    initial_sidebar_state="expanded",
)

init_session_state(st.session_state)
st.markdown(get_custom_css(), unsafe_allow_html=True)


@st.dialog("Switch Learning Space?")
def _show_mode_switch_dialog(switch_req: dict[str, str]) -> None:
    """Interactive dialog preventing accidental conversation loss when switching modes."""
    from_mode = switch_req["from_mode"]
    to_mode = switch_req["to_mode"]
    source_conv = get_mode_conversation(st.session_state, from_mode)

    st.markdown(
        f"You have an active **{from_mode}** conversation "
        f"(`{source_conv['conversation_id']}`, **{len(source_conv['messages'])} messages**)."
    )
    st.markdown(f"How would you like to transition into **{to_mode}**?")

    if st.button(
        "Continue Existing Conversation",
        key="dlg_continue",
        type="primary",
        use_container_width=True,
    ):
        continue_existing_conversation(
            st.session_state,
            from_mode=from_mode,
            to_mode=to_mode,
        )
        st.session_state["last_feedback"] = f"Continued conversation into {to_mode}."
        st.rerun()
    st.caption(
        f"Carries your {from_mode} history and session ID into {to_mode} with {to_mode} instructions."
    )

    if st.button(
        "Start Fresh Conversation",
        key="dlg_fresh",
        use_container_width=True,
    ):
        start_fresh_conversation(st.session_state, to_mode=to_mode)
        st.session_state["last_feedback"] = f"Started a fresh {to_mode} session."
        st.rerun()
    st.caption(
        f"Opens a clean {to_mode} chat without deleting any previously saved conversations."
    )

    if st.button(
        "Save and Switch",
        key="dlg_save_switch",
        use_container_width=True,
    ):
        save_and_switch_conversation(
            st.session_state,
            from_mode=from_mode,
            to_mode=to_mode,
        )
        st.session_state["last_feedback"] = f"Saved {from_mode} chat and switched to {to_mode}."
        st.rerun()
    st.caption(
        f"Saves your {from_mode} conversation to history and starts a new {to_mode} session."
    )

    if st.button("Cancel", key="dlg_cancel", use_container_width=True):
        st.session_state["pending_mode_switch"] = None
        st.rerun()


def _render_study_timer() -> None:
    """Render the interactive study/break countdown timer in the sidebar."""
    timer_just_finished = sync_timer(st.session_state)
    if timer_just_finished:
        if st.session_state["timer_is_break"]:
            st.session_state["dragon_mood"] = "happy"
            st.session_state["dragon_whisper"] = (
                "Break complete! Wisp is awake and ready for your next study spark."
            )
            st.session_state["last_feedback"] = "Break complete—ready to study!"
        else:
            st.session_state["dragon_mood"] = "sleepy"
            st.session_state["dragon_whisper"] = (
                "Study sprint finished! Take a cozy break, stretch, and rest your eyes."
            )
            st.session_state["last_feedback"] = "Study timer complete—time for a quick break."
        st.rerun()

    label = "Break Timer" if st.session_state["timer_is_break"] else "Study Timer"
    st.markdown(f"<div class='sidebar-card-title'>{label}</div>", unsafe_allow_html=True)
    st.markdown(
        f"<div class='timer-readout'>{format_mmss(st.session_state['timer_remaining_sec'])}</div>",
        unsafe_allow_html=True,
    )

    p1, p2, p3 = st.columns(3)
    with p1:
        if st.button("25m", key="timer_25m", use_container_width=True, help="25-minute study focus"):
            configure_timer(st.session_state, minutes=25, is_break=False)
            st.session_state["dragon_mood"] = "idle"
            st.session_state["dragon_whisper"] = "25-minute Focus Timer ready! Let's do this."
            st.session_state["last_feedback"] = "Timer set to 25-minute Focus."
            st.rerun()
    with p2:
        if st.button("15m", key="timer_15m", use_container_width=True, help="15-minute study sprint"):
            configure_timer(st.session_state, minutes=15, is_break=False)
            st.session_state["dragon_mood"] = "idle"
            st.session_state["dragon_whisper"] = "15-minute Sprint Timer ready!"
            st.session_state["last_feedback"] = "Timer set to 15-minute Sprint."
            st.rerun()
    with p3:
        if st.button("5m", key="timer_5m", use_container_width=True, help="5-minute cozy break"):
            configure_timer(st.session_state, minutes=5, is_break=True)
            st.session_state["dragon_mood"] = "sleepy"
            st.session_state["dragon_whisper"] = (
                "Cozy 5-minute break mode. Rest your eyes and let ideas settle!"
            )
            st.session_state["last_feedback"] = "Break mode active (5 minutes)."
            st.rerun()

    c1, c2 = st.columns(2)
    with c1:
        if st.session_state["timer_running"]:
            if st.button("Pause", key="timer_pause", use_container_width=True):
                pause_timer(st.session_state)
                st.session_state["last_feedback"] = "Timer paused."
                st.rerun()
        else:
            if st.button("Start", key="timer_start", use_container_width=True):
                start_timer(st.session_state)
                if st.session_state["timer_is_break"]:
                    st.session_state["dragon_mood"] = "sleepy"
                    st.session_state["dragon_whisper"] = "Break timer started—Wisp is resting on a cloud."
                else:
                    st.session_state["dragon_mood"] = "happy"
                    st.session_state["dragon_whisper"] = "Study timer started—Wisp is cheering you on!"
                st.session_state["last_feedback"] = "Timer started."
                st.rerun()
    with c2:
        if st.button("Reset", key="timer_reset", use_container_width=True):
            reset_timer(st.session_state)
            if st.session_state["dragon_mood"] == "sleepy":
                st.session_state["dragon_mood"] = "idle"
            st.session_state["last_feedback"] = "Timer reset."
            st.rerun()


@st.fragment(run_every=1)
def _render_live_timer_fragment() -> None:
    """Live 1-second timer fragment when active."""
    _render_study_timer()


# ---------------------------------------------------------------------------
# Sidebar: Wisp's Learning Journey, Spaces, History, Progress, Timer, Tools
# ---------------------------------------------------------------------------
api_key, key_source = resolve_gemini_api_key()
progress = get_rank_and_progress(st.session_state["xp"])
total_counts = get_total_session_counts(st.session_state)
current_screen = st.session_state["current_screen"]
treasure_count = len(st.session_state["treasure_chest"])

with st.sidebar:
    st.markdown(f"### {DRAGON_NAME}'s Learning Journey")

    nav1, nav2 = st.columns(2)
    with nav1:
        if st.button(
            "Home",
            key="sb_nav_home",
            use_container_width=True,
            type="primary" if current_screen == "Home" else "secondary",
        ):
            st.session_state["current_screen"] = "Home"
            st.session_state["dragon_mood"] = "happy"
            st.session_state["dragon_whisper"] = "Welcome back!"
            st.session_state["show_roam_bubble"] = True
            st.rerun()
    with nav2:
        if st.button(
            f"Chest ({treasure_count})",
            key="sb_nav_chest",
            use_container_width=True,
            type="primary" if current_screen == "Treasure Chest" else "secondary",
        ):
            st.session_state["current_screen"] = "Treasure Chest"
            st.session_state["dragon_mood"] = "curious"
            st.session_state["dragon_whisper"] = "Look at our saved notes!"
            st.session_state["show_roam_bubble"] = True
            st.rerun()

    st.markdown("<div class='sidebar-card-title'>Learning Spaces</div>", unsafe_allow_html=True)
    for mode_name in LEARNING_MODES:
        is_current = current_screen == mode_name
        mode_msgs = len(get_mode_conversation(st.session_state, mode_name)["messages"])
        suffix = f" ({mode_msgs})" if mode_msgs > 0 else ""
        if st.button(
            f"{mode_name}{suffix}",
            key=f"sb_mode_{mode_name}",
            use_container_width=True,
            type="primary" if is_current else "secondary",
        ):
            request_mode_navigation(st.session_state, mode_name)
            st.rerun()

    # Conversation History across active & saved sessions
    saved_convs = st.session_state.get("saved_conversations", [])
    with st.expander(f"Conversation History ({len(saved_convs)} saved)", expanded=False):
        if not saved_convs:
            st.caption("Saved conversations from 'Save Session' or 'Save and Switch' appear here.")
        else:
            for item in saved_convs:
                st.markdown(
                    f"**{item['title']}**  \n<small>{item['mode']} · {len(item['messages'])} msgs</small>",
                    unsafe_allow_html=True,
                )
                if st.button(
                    "Reopen",
                    key=f"sb_reopen_{item['conversation_id']}",
                    use_container_width=True,
                ):
                    load_saved_conversation(st.session_state, item["conversation_id"])
                    st.rerun()

    st.divider()

    st.markdown("<div class='sidebar-card-title'>Progress & Stars</div>", unsafe_allow_html=True)
    st.markdown(
        f"**Rank:** {progress['rank']}  \n"
        f"**XP:** {progress['xp']} &middot; **Stars:** {progress['stars']}"
    )
    st.progress(progress["star_progress"])
    st.caption(f"{progress['xp_to_next_star']} XP until your next star")

    with st.expander(
        f"Achievements ({len(st.session_state['achievements'])}/{len(ACHIEVEMENTS)})",
        expanded=False,
    ):
        unlocked = set(st.session_state["achievements"])
        for ach in ACHIEVEMENTS:
            badge = "Unlocked" if ach.id in unlocked else "Locked"
            st.markdown(
                f"**{ach.title}** — *{badge}*  \n<small>{ach.description}</small>",
                unsafe_allow_html=True,
            )

    st.divider()

    if st.session_state["timer_running"]:
        _render_live_timer_fragment()
    else:
        _render_study_timer()

    st.divider()

    st.markdown("<div class='sidebar-card-title'>Session Tools</div>", unsafe_allow_html=True)
    st.caption(
        f"Conversation counter: **{total_counts['total']}** messages across active spaces "
        f"({total_counts['user']} yours, {total_counts['assistant']} {DRAGON_NAME})"
    )

    active_export_msgs = (
        get_mode_conversation(st.session_state, current_screen)["messages"]
        if current_screen in LEARNING_MODES
        else [
            msg
            for conv in st.session_state["active_conversations"].values()
            for msg in conv["messages"]
        ]
    )
    export_md = export_conversation_markdown(active_export_msgs)
    st.download_button(
        "Download Conversation Notes",
        data=export_md,
        file_name=f"{DRAGON_NAME.lower()}_study_notes.md",
        mime="text/markdown",
        disabled=len(active_export_msgs) == 0,
        use_container_width=True,
        key="download_chat_btn",
    )

    with st.expander("Model & API Settings", expanded=False):
        model_choice = st.selectbox(
            "Gemini model",
            options=FALLBACK_GEMINI_MODELS,
            index=(
                FALLBACK_GEMINI_MODELS.index(st.session_state["selected_model"])
                if st.session_state["selected_model"] in FALLBACK_GEMINI_MODELS
                else 0
            ),
            key="model_select",
        )
        st.session_state["selected_model"] = model_choice
        if key_source == "environment":
            st.success("Gemini API key loaded from environment (.env).")
        elif key_source == "streamlit_secrets":
            st.success("Gemini API key loaded from Streamlit Secrets.")
        else:
            st.warning("No Gemini API key detected yet.")


# ---------------------------------------------------------------------------
# Dialog Check (Session Switching Dialogue)
# ---------------------------------------------------------------------------
if st.session_state.get("pending_mode_switch"):
    _show_mode_switch_dialog(st.session_state["pending_mode_switch"])

# ---------------------------------------------------------------------------
# Main Workspace: Animated Wisp Hero Stage + Active Independent Screen
# ---------------------------------------------------------------------------
hero_slot = st.empty()
hero_slot.markdown(
    render_hero_banner_html(
        mood=st.session_state["dragon_mood"],
        whisper=st.session_state["dragon_whisper"],
        current_screen=current_screen,
        stars=progress["stars"],
        xp=progress["xp"],
    ),
    unsafe_allow_html=True,
)

if st.session_state.get("last_feedback"):
    st.toast(st.session_state["last_feedback"])
    st.session_state["last_feedback"] = None

if not api_key:
    st.info(
        f"To start chatting with **{APP_BRAND}**, set `GEMINI_API_KEY` in a local `.env` file "
        "(copy `.env.example` to `.env`) or in Streamlit Cloud Secrets."
    )

if current_screen == "Home":
    render_home_screen()
elif current_screen == "Study Buddy":
    render_study_buddy_screen(hero_slot)
elif current_screen == "Coding Companion":
    render_coding_companion_screen(hero_slot)
elif current_screen == "Quiz Corner":
    render_quiz_corner_screen(hero_slot)
elif current_screen == "Explain Simply":
    render_explain_simply_screen(hero_slot)
elif current_screen == "Treasure Chest":
    render_treasure_chest_screen()

# Sync the live autonomous roaming dragon companion (walks, flies, drags, reacts)
st.session_state["dragon_seq"] = st.session_state.get("dragon_seq", 0) + 1
show_bubble = bool(st.session_state.pop("show_roam_bubble", False))
inject_roaming_wisp(
    anim_state=st.session_state["dragon_mood"],
    prop=get_prop_for_screen(current_screen),
    whisper=st.session_state["dragon_whisper"],
    seq=st.session_state["dragon_seq"],
    show_bubble=show_bubble,
)
