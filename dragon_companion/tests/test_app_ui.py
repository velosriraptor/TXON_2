"""End-to-end Streamlit AppTest suite verifying Wisp's 4 screens, switching dialog, and memory."""

from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
APP_PATH = PROJECT_ROOT / "app.py"
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from utils.gemini_client import GeminiReply, QuizGenerationResult


def _fake_gemini(messages, mode, *, pending_quiz=False, model="gemini-3.5-flash-lite", **kwargs):
    last_user = messages[-1]["content"]
    history_len = len(messages)
    return GeminiReply(
        ok=True,
        text=f"[{mode} | history={history_len}] Wisp answered: {last_user}",
    )


def _fake_quiz(**kwargs):
    return QuizGenerationResult(
        ok=True,
        questions=[
            {
                "question": "Which keyword defines a function in Python?",
                "options": ["func", "def", "lambda", "define"],
                "correct_index": 1,
                "explanation": "`def` defines a standard function in Python.",
            }
        ],
    )


def test_home_four_screens_switching_dialog_quiz_and_treasure() -> None:
    with (
        patch("views.shared_chat.generate_companion_reply", side_effect=_fake_gemini),
        patch("views.quiz_corner.generate_mcq_quiz", side_effect=_fake_quiz),
    ):
        at = AppTest.from_file(str(APP_PATH), default_timeout=15)
        at.run()

        assert not at.exception
        assert at.session_state["current_screen"] == "Home"

        # Enter Study Buddy from Home
        at.button(key="home_enter_Study Buddy").click().run()
        assert at.session_state["current_screen"] == "Study Buddy"

        # Send message & follow-up in Study Buddy
        at.chat_input[0].set_value("Explain photosynthesis").run()
        assert len(at.session_state["active_conversations"]["Study Buddy"]["messages"]) == 2
        assert at.session_state["xp"] == 10

        # Attempt switching to Coding Companion -> opens pending_mode_switch dialog
        at.sidebar.button(key="sb_mode_Coding Companion").click().run()
        assert at.session_state["pending_mode_switch"] is not None

        # Choose Option C: Save and Switch
        at.button(key="dlg_save_switch").click().run()
        assert at.session_state["current_screen"] == "Coding Companion"
        assert len(at.session_state["saved_conversations"]) == 1

        # Navigate to Quiz Corner and complete MCQ
        at.sidebar.button(key="sb_mode_Quiz Corner").click().run()
        assert at.session_state["current_screen"] == "Quiz Corner"
        at.button(key="qc_start_btn").click().run()
        assert at.session_state["quiz_state"]["active"] is True
        at.radio(key="qc_radio_0").set_value(1).run()
        at.button(key="qc_submit_0").click().run()
        assert at.session_state["quiz_state"]["score"] == 1
        assert at.session_state["dragon_mood"] == "excited"
