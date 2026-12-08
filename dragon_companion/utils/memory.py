"""Session memory management for active conversations."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, MutableMapping

from google.genai import types

from config import DEFAULT_GEMINI_MODEL, DRAGON_MOODS, MAX_HISTORY_MESSAGES
from utils.sessions import init_conversations_state


def init_session_state(state: MutableMapping[str, Any]) -> None:
    """Initialize all required session state keys with safe defaults."""
    defaults: dict[str, Any] = {
        "messages": [],
        "learning_mode": "Study Buddy",
        "dragon_mood": "idle",
        "dragon_whisper": DRAGON_MOODS["idle"]["default_whisper"],
        "dragon_seq": 0,
        "xp": 0,
        "achievements": [],
        "stats": {
            "exchanges_completed": 0,
            "quick_actions_completed": 0,
            "quizzes_completed": 0,
            "quiz_questions_answered": 0,
            "coding_completed": 0,
            "treasures_saved": 0,
        },
        "awarded_treasure_msg_ids": [],
        "pending_quiz": False,
        "treasure_chest": [],
        "selected_model": DEFAULT_GEMINI_MODEL,
        "timer_duration_sec": 25 * 60,
        "timer_remaining_sec": 25 * 60,
        "timer_running": False,
        "timer_last_tick": None,
        "timer_is_break": False,
        "pending_prompt": None,
        "quiz_state": {
            "active": False,
            "topic": "",
            "difficulty": "Beginner",
            "questions": [],
            "current_index": 0,
            "score": 0,
            "answers": {},
            "completed": False,
        },
        "last_error": None,
        "last_feedback": None,
    }
    for key, value in defaults.items():
        if key not in state:
            state[key] = value
    init_conversations_state(state)


def append_message(
    state: MutableMapping[str, Any],
    role: str,
    content: str,
    mode: str,
) -> dict[str, str]:
    """Append a validated chat message to flat session memory (legacy helper)."""
    if role not in {"user", "assistant"}:
        raise ValueError(f"Unsupported message role: {role}")

    record = {
        "id": uuid.uuid4().hex[:10],
        "role": role,
        "content": content.strip(),
        "mode": mode,
        "timestamp": datetime.now().strftime("%H:%M"),
    }
    state["messages"].append(record)
    return record


def clear_conversation(state: MutableMapping[str, Any]) -> None:
    """Reset the active conversation history while keeping study tools tidy."""
    state["messages"] = []
    state["pending_quiz"] = False
    state["pending_prompt"] = None
    state["dragon_mood"] = "idle"
    state["dragon_whisper"] = (
        "Fresh parchment! Our previous chat was cleared, so we're starting a brand-new session."
    )


def build_gemini_contents(
    messages: list[dict[str, Any]],
    max_messages: int = MAX_HISTORY_MESSAGES,
) -> list[types.Content]:
    """Convert session messages into Gemini ``types.Content`` history."""
    valid = [m for m in messages if m.get("content", "").strip()]
    if max_messages > 0 and len(valid) > max_messages:
        valid = valid[-max_messages:]

    while valid and valid[0].get("role") != "user":
        valid = valid[1:]

    contents: list[types.Content] = []
    for msg in valid:
        gemini_role = "user" if msg["role"] == "user" else "model"
        contents.append(
            types.Content(
                role=gemini_role,
                parts=[types.Part.from_text(text=msg["content"])],
            )
        )
    return contents


def get_conversation_counts(messages: list[dict[str, Any]]) -> dict[str, int]:
    """Return message counts for a message list."""
    user_count = sum(1 for m in messages if m.get("role") == "user")
    assistant_count = sum(1 for m in messages if m.get("role") == "assistant")
    return {
        "total": len(messages),
        "user": user_count,
        "assistant": assistant_count,
    }
