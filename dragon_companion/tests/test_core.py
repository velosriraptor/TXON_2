"""Core unit, session-switching, quiz, animation, and performance tests for Wisp AI."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from google.genai import errors as genai_errors

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config import APP_BRAND, ASSETS_DIR, DRAGON_MOODS, DRAGON_NAME, LEARNING_MODES
from utils.dragon_animator import (
    ALL_EXPRESSIONS,
    build_living_wisp_svg,
    get_dragon_animation_css,
)
from utils.gamification import (
    get_rank_and_progress,
    record_completed_exchange,
    record_quiz_corner_progress,
    record_treasure_saved,
)
from utils.gemini_client import generate_companion_reply, generate_mcq_quiz
from utils.memory import build_gemini_contents, init_session_state
from utils.prompts import build_system_instruction, build_welcome_message
from utils.sessions import (
    append_mode_message,
    clear_mode_conversation,
    continue_existing_conversation,
    get_mode_conversation,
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
from utils.treasure import (
    is_message_saved,
    remove_from_treasure_chest,
    save_to_treasure_chest,
)
from utils.ui_theme import (
    get_custom_css,
    get_prop_for_screen,
    load_svg_data_uri,
    render_hero_banner_html,
    render_mode_card_html,
)


def test_deployment_package_resolution_and_exports() -> None:
    import utils
    import utils.dragon_animator as animator

    animator_path = PROJECT_ROOT / "utils" / "dragon_animator.py"
    assert animator_path.exists()
    assert callable(animator.inject_roaming_wisp)
    assert callable(utils.inject_roaming_wisp)
    assert "inject_roaming_wisp" in animator.__all__

    # Simulate running from parent directory without dragon_companion on sys.path
    app_source = (PROJECT_ROOT / "app.py").read_text(encoding="utf-8")
    assert "sys.path.insert(0, str(APP_DIR))" in app_source


def test_branding_and_four_learning_spaces() -> None:
    assert DRAGON_NAME == "Wisp"
    assert APP_BRAND == "Wisp AI"
    assert list(LEARNING_MODES.keys()) == [
        "Study Buddy",
        "Coding Companion",
        "Quiz Corner",
        "Explain Simply",
    ]
    assert "Wisp" in build_welcome_message()
    assert "pipkin" not in build_welcome_message().lower()


def test_per_mode_isolation_and_all_three_switching_options() -> None:
    state: dict = {}
    init_session_state(state)

    # Start in Study Buddy and add 2 messages
    assert request_mode_navigation(state, "Study Buddy") is True
    append_mode_message(state, "Study Buddy", "user", "Explain photosynthesis.")
    append_mode_message(state, "Study Buddy", "assistant", "Plants convert sunlight into energy.")
    sb_conv = get_mode_conversation(state, "Study Buddy")
    orig_id = sb_conv["conversation_id"]
    assert len(sb_conv["messages"]) == 2

    # Switching to Coding Companion opens pending_mode_switch instead of overwriting
    navigated = request_mode_navigation(state, "Coding Companion")
    assert navigated is False
    assert state["pending_mode_switch"] == {
        "from_mode": "Study Buddy",
        "to_mode": "Coding Companion",
    }

    # Option A: Continue Existing Conversation (preserves conversation_id and history)
    continued = continue_existing_conversation(
        state, from_mode="Study Buddy", to_mode="Coding Companion"
    )
    assert continued["conversation_id"] == orig_id
    assert continued["mode"] == "Coding Companion"
    assert len(continued["messages"]) == 2
    assert state["current_screen"] == "Coding Companion"
    assert len(get_mode_conversation(state, "Study Buddy")["messages"]) == 0

    # Option C: Save and Switch from Coding Companion -> Explain Simply
    save_and_switch_conversation(
        state, from_mode="Coding Companion", to_mode="Explain Simply"
    )
    assert len(state["saved_conversations"]) == 1
    assert state["saved_conversations"][0]["conversation_id"] == orig_id
    assert state["current_screen"] == "Explain Simply"
    assert len(get_mode_conversation(state, "Explain Simply")["messages"]) == 0

    # Add a message in Explain Simply, then Option B: Start Fresh in Quiz Corner
    append_mode_message(state, "Explain Simply", "user", "Explain gravity simply.")
    start_fresh_conversation(state, to_mode="Quiz Corner")
    assert state["current_screen"] == "Quiz Corner"
    assert len(get_mode_conversation(state, "Quiz Corner")["messages"]) == 0
    # Saved conversations are NOT deleted by Start Fresh
    assert len(state["saved_conversations"]) == 1

    # Reopen saved conversation restores it cleanly
    assert load_saved_conversation(state, orig_id) is True
    assert state["current_screen"] == "Coding Companion"
    assert get_mode_conversation(state, "Coding Companion")["conversation_id"] == orig_id

    # Clear only that mode's active conversation
    clear_mode_conversation(state, "Coding Companion")
    assert get_mode_conversation(state, "Coding Companion")["messages"] == []
    assert len(get_mode_conversation(state, "Explain Simply")["messages"]) == 1


def test_living_dragon_svg_states_props_and_html_compaction() -> None:
    expected_props = {
        "Study Buddy": "book",
        "Coding Companion": "laptop",
        "Quiz Corner": "star",
        "Explain Simply": "lightbulb",
        "Home": "none",
    }
    for screen, prop in expected_props.items():
        assert get_prop_for_screen(screen) == prop

    assert ALL_EXPRESSIONS == (
        "idle",
        "happy",
        "curious",
        "thinking",
        "sleepy",
        "excited",
        "surprised",
    )
    for anim_state in ALL_EXPRESSIONS:
        for prop in ("none", "book", "laptop", "star", "lightbulb"):
            svg = build_living_wisp_svg(anim_state=anim_state, prop=prop, instance_id="test")
            assert f"wisp-state-{anim_state}" in svg
            assert "wisp-tail" in svg
            assert "wisp-foot-l" in svg
            assert "wisp-wing-l" in svg
            assert "\n" not in svg

    anim_css = get_dragon_animation_css()
    assert "prefers-reduced-motion" in anim_css
    assert "wisp-roam-layer" in anim_css
    assert "wisp-loco-walking" in anim_css
    assert "wisp-loco-flying" in anim_css

    # Verify Home Screen & Hero Banner HTML never contain newlines or 4-space Markdown code blocks
    hero_html = render_hero_banner_html(
        mood="happy",
        whisper="Welcome back!",
        current_screen="Home",
        stars=1,
        xp=50,
    )
    assert "\n" not in hero_html
    assert hero_html.startswith("<div class=\"companion-hero\">")

    for mode_name in LEARNING_MODES:
        card_html = render_mode_card_html(mode_name, 0)
        assert "\n" not in card_html
        assert card_html.startswith("<div class=\"mode-card\"")


def test_system_prompt_consistency_and_caching() -> None:
    for mode_name in LEARNING_MODES:
        prompt = build_system_instruction(mode_name)
        assert DRAGON_NAME in prompt
        assert mode_name in prompt
        assert "strictly limited to the messages in this active session" in prompt
        assert "Never invent facts" in prompt

    assert build_system_instruction("Study Buddy") is build_system_instruction("Study Buddy")


def test_gemini_client_and_mcq_quiz_generator() -> None:
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = SimpleNamespace(
        text="Sure! Here is a follow-up example based on your first question."
    )

    messages = [
        {"role": "user", "content": "Explain lists in Python."},
        {"role": "assistant", "content": "Lists are ordered, mutable collections."},
        {"role": "user", "content": "Can you show an example of the mutability you mentioned?"},
    ]

    reply = generate_companion_reply(
        messages,
        mode="Coding Companion",
        pending_quiz=False,
        client=mock_client,
    )
    assert reply.ok is True
    call_kwargs = mock_client.models.generate_content.call_args.kwargs
    assert len(call_kwargs["contents"]) == 3
    assert "Coding Companion" in call_kwargs["config"].system_instruction

    # MCQ Quiz generation
    quiz_payload = json.dumps(
        {
            "questions": [
                {
                    "question": "Which Python data type is immutable?",
                    "options": ["list", "dict", "tuple", "set"],
                    "correct_index": 2,
                    "explanation": "Tuples cannot be modified after creation.",
                }
            ]
        }
    )
    mock_client.models.generate_content.return_value = SimpleNamespace(text=quiz_payload)
    quiz_res = generate_mcq_quiz(
        topic="Python Fundamentals", difficulty="Beginner", num_questions=1, client=mock_client
    )
    assert quiz_res.ok is True
    assert len(quiz_res.questions) == 1
    assert quiz_res.questions[0]["correct_index"] == 2


def test_gemini_client_handles_errors() -> None:
    assert generate_companion_reply([], mode="Study Buddy").error_type == "empty_input"

    client_403 = MagicMock()
    client_403.models.generate_content.side_effect = genai_errors.APIError(
        403, {"error": {"message": "API_KEY_INVALID"}}
    )
    assert (
        generate_companion_reply(
            [{"role": "user", "content": "Hi"}], mode="Study Buddy", client=client_403
        ).error_type
        == "invalid_api_key"
    )

    client_429 = MagicMock()
    client_429.models.generate_content.side_effect = genai_errors.APIError(
        429, {"error": {"message": "RESOURCE_EXHAUSTED"}}
    )
    assert (
        generate_companion_reply(
            [{"role": "user", "content": "Hi"}], mode="Study Buddy", client=client_429
        ).error_type
        == "rate_limit"
    )

    client_net = MagicMock()
    client_net.models.generate_content.side_effect = ConnectionError("Network unreachable")
    assert (
        generate_companion_reply(
            [{"role": "user", "content": "Hi"}], mode="Study Buddy", client=client_net
        ).error_type
        == "connection_error"
    )


def test_gamification_quiz_corner_and_treasure() -> None:
    state: dict = {}
    init_session_state(state)

    res1 = record_completed_exchange(state, mode="Study Buddy")
    assert res1["xp_gained"] == 10
    assert "first_spark" in state["achievements"]

    qres = record_quiz_corner_progress(state, is_correct=True, quiz_completed=True)
    assert qres["xp_gained"] == 40
    assert "quiz_challenger" in state["achievements"]

    prog = get_rank_and_progress(state["xp"])
    assert prog["xp"] == 50
    assert prog["stars"] == 1
    assert prog["rank"] == "Cloudbound Drake"

    assert save_to_treasure_chest(state, message_id="m1", content="Note", mode="Study Buddy") is True
    assert is_message_saved(state, "m1") is True
    unlocked_1 = record_treasure_saved(state, "m1")
    unlocked_2 = record_treasure_saved(state, "m1")
    assert len(unlocked_1) == 1
    assert unlocked_2 == []
    assert remove_from_treasure_chest(state, "m1") is True


def test_study_tools_and_cached_assets() -> None:
    state: dict = {}
    init_session_state(state)

    configure_timer(state, minutes=5, is_break=True)
    assert format_mmss(state["timer_remaining_sec"]) == "05:00"
    start_timer(state, now=1000.0)
    assert sync_timer(state, now=1305.0) is True
    assert state["timer_remaining_sec"] == 0
    pause_timer(state, now=1305.0)
    reset_timer(state)
    assert state["timer_remaining_sec"] == 300

    md = export_conversation_markdown(
        [{"role": "user", "content": "Hi", "mode": "Study Buddy", "timestamp": "10:00"}]
    )
    assert f"# {DRAGON_NAME} Study Session Notes" in md

    assert (ASSETS_DIR / "dragon_avatar.svg").exists()
    for mood_cfg in DRAGON_MOODS.values():
        assert (ASSETS_DIR / mood_cfg["asset"]).exists()
        assert load_svg_data_uri(mood_cfg["asset"]).startswith("data:image/svg+xml;base64,")

    start = time.perf_counter()
    css1 = get_custom_css()
    css2 = get_custom_css()
    assert css1 is css2
    assert (time.perf_counter() - start) * 1000 < 25.0
