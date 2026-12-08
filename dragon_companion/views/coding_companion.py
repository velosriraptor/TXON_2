"""Coding Companion screen: dedicated programming & debugging workspace."""

from __future__ import annotations

import streamlit as st

from config import CODING_LANGUAGES, DRAGON_NAME
from views.shared_chat import (
    execute_mode_turn,
    render_mode_chat_stream,
    render_mode_topbar,
)

MODE_NAME = "Coding Companion"


def render_coding_companion_screen(hero_slot) -> None:
    """Render the dedicated Coding Companion workspace."""
    render_mode_topbar(MODE_NAME)

    with st.container(border=True):
        st.markdown("**Code Workbench**")
        lang_col, note_col = st.columns([1.2, 2.8])
        with lang_col:
            language = st.selectbox(
                "Programming language",
                options=CODING_LANGUAGES,
                key="cc_lang_select",
            )
        with note_col:
            code_goal = st.text_input(
                "Optional error message or goal",
                placeholder="e.g., IndexError on line 4, or make this cleaner",
                key="cc_goal_input",
            )

        code_snippet = st.text_area(
            "Paste your code snippet",
            height=135,
            placeholder="def greet(names):\n    for i in range(len(names) + 1):\n        print(names[i])",
            key="cc_code_area",
        )

        a1, a2, a3 = st.columns(3)
        with a1:
            if st.button("Debug Code", key="cc_debug_btn", use_container_width=True):
                if code_snippet.strip():
                    extra = f" Context/error: {code_goal.strip()}." if code_goal.strip() else ""
                    prompt = (
                        f"Please debug this {language} code, explain the root cause step by step, "
                        f"and provide the corrected code.{extra}\n\n```{language.lower()}\n{code_snippet.strip()}\n```"
                    )
                    st.session_state["pending_prompt"] = {
                        "mode": MODE_NAME,
                        "action_id": "debug",
                        "prompt": prompt,
                    }
                    st.rerun()
                else:
                    st.session_state["last_error"] = "Paste a code snippet above to debug it."
        with a2:
            if st.button("Explain Code", key="cc_explain_btn", use_container_width=True):
                if code_snippet.strip():
                    prompt = (
                        f"Explain this {language} code line by line in clear, beginner-friendly terms:\n\n"
                        f"```{language.lower()}\n{code_snippet.strip()}\n```"
                    )
                    st.session_state["pending_prompt"] = {
                        "mode": MODE_NAME,
                        "action_id": "explain_code",
                        "prompt": prompt,
                    }
                    st.rerun()
                else:
                    st.session_state["last_error"] = "Paste a code snippet above to explain it."
        with a3:
            if st.button("Improve & Refactor", key="cc_improve_btn", use_container_width=True):
                if code_snippet.strip():
                    extra = f" Goal: {code_goal.strip()}." if code_goal.strip() else ""
                    prompt = (
                        f"Suggest practical improvements and a clean refactor for this {language} code, "
                        f"explaining why each change helps.{extra}\n\n"
                        f"```{language.lower()}\n{code_snippet.strip()}\n```"
                    )
                    st.session_state["pending_prompt"] = {
                        "mode": MODE_NAME,
                        "action_id": "improve",
                        "prompt": prompt,
                    }
                    st.rerun()
                else:
                    st.session_state["last_error"] = "Paste a code snippet above to improve it."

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
        f"Ask {DRAGON_NAME} a {language} or debugging question...",
        key="cc_chat_input",
    )
    if user_input is not None:
        if not user_input.strip():
            st.session_state["last_error"] = f"Please type a programming question for {DRAGON_NAME}."
            st.rerun()
        execute_mode_turn(
            mode_name=MODE_NAME,
            user_text=user_input,
            hero_slot=hero_slot,
        )
        st.rerun()
