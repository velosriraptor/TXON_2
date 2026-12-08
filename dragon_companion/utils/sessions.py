"""Structured per-mode conversation management and session switching."""

from __future__ import annotations

import copy
import uuid
from datetime import datetime
from typing import Any, MutableMapping

from config import DRAGON_NAME, LEARNING_MODES


def _now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def create_conversation(mode: str) -> dict[str, Any]:
    """Create a fresh isolated conversation record for a learning mode."""
    now = _now_str()
    return {
        "conversation_id": f"conv_{uuid.uuid4().hex[:8]}",
        "mode": mode,
        "title": f"New {mode} Session",
        "messages": [],
        "created_at": now,
        "last_activity": now,
    }


def init_conversations_state(state: MutableMapping[str, Any]) -> None:
    """Ensure structured conversation state keys exist."""
    if "active_conversations" not in state:
        state["active_conversations"] = {
            mode: create_conversation(mode) for mode in LEARNING_MODES
        }
    else:
        for mode in LEARNING_MODES:
            if mode not in state["active_conversations"]:
                state["active_conversations"][mode] = create_conversation(mode)

    if "saved_conversations" not in state:
        state["saved_conversations"] = []
    if "current_screen" not in state:
        state["current_screen"] = "Home"
    if "last_active_mode" not in state:
        state["last_active_mode"] = None
    if "pending_mode_switch" not in state:
        state["pending_mode_switch"] = None


def get_mode_conversation(state: MutableMapping[str, Any], mode: str) -> dict[str, Any]:
    """Return the active conversation dict for a given learning mode."""
    init_conversations_state(state)
    return state["active_conversations"][mode]


def append_mode_message(
    state: MutableMapping[str, Any],
    mode: str,
    role: str,
    content: str,
) -> dict[str, str]:
    """Append a message to a specific mode's conversation without touching other modes."""
    if role not in {"user", "assistant"}:
        raise ValueError(f"Unsupported message role: {role}")

    conv = get_mode_conversation(state, mode)
    cleaned = content.strip()
    record = {
        "id": uuid.uuid4().hex[:10],
        "role": role,
        "content": cleaned,
        "mode": mode,
        "timestamp": datetime.now().strftime("%H:%M"),
    }
    conv["messages"].append(record)
    conv["last_activity"] = _now_str()
    if role == "user" and conv["title"].startswith("New "):
        conv["title"] = cleaned[:52] + ("..." if len(cleaned) > 52 else "")
    return record


def clear_mode_conversation(state: MutableMapping[str, Any], mode: str) -> None:
    """Reset only the specified mode's active conversation."""
    init_conversations_state(state)
    state["active_conversations"][mode] = create_conversation(mode)
    state["pending_quiz"] = False
    state["pending_prompt"] = None
    state["dragon_mood"] = "idle"
    state["dragon_whisper"] = (
        f"Fresh parchment in {mode}! Ready whenever you are."
    )


def save_conversation_snapshot(
    state: MutableMapping[str, Any],
    conv: dict[str, Any],
) -> bool:
    """Save or update a non-empty conversation in ``saved_conversations``."""
    if not conv.get("messages"):
        return False

    snapshot = copy.deepcopy(conv)
    saved_list: list[dict[str, Any]] = state["saved_conversations"]
    existing_idx = next(
        (i for i, item in enumerate(saved_list) if item["conversation_id"] == snapshot["conversation_id"]),
        None,
    )
    if existing_idx is not None:
        saved_list.pop(existing_idx)
    saved_list.insert(0, snapshot)
    return True


MODE_ENTRY_REACTIONS: dict[str, tuple[str, str]] = {
    "Study Buddy": ("curious", "Let's learn something!"),
    "Coding Companion": ("curious", "Need a little help?"),
    "Quiz Corner": ("excited", "Let's test those skills!"),
    "Explain Simply": ("happy", "Let's make this simple!"),
}


def _apply_mode_reaction(state: MutableMapping[str, Any], target_mode: str, whisper_override: str | None = None) -> None:
    mood, default_msg = MODE_ENTRY_REACTIONS.get(target_mode, ("happy", "Let's learn something!"))
    state["dragon_mood"] = mood
    state["dragon_whisper"] = whisper_override or default_msg
    state["show_roam_bubble"] = True


def request_mode_navigation(state: MutableMapping[str, Any], target_mode: str) -> bool:
    """Navigate to ``target_mode``, opening the switching dialog if another mode has an active chat.

    Returns:
        True if navigated immediately, False if a session-switching dialog is now pending.
    """
    init_conversations_state(state)
    current = state.get("current_screen", "Home")
    if current == target_mode:
        return True

    source_mode: str | None = None
    if current in LEARNING_MODES:
        source_mode = current
    elif state.get("last_active_mode") in LEARNING_MODES and state["last_active_mode"] != target_mode:
        source_mode = state["last_active_mode"]

    if source_mode and source_mode != target_mode:
        source_conv = get_mode_conversation(state, source_mode)
        if source_conv.get("messages"):
            state["pending_mode_switch"] = {
                "from_mode": source_mode,
                "to_mode": target_mode,
            }
            return False

    state["current_screen"] = target_mode
    state["learning_mode"] = target_mode
    state["last_active_mode"] = target_mode
    _apply_mode_reaction(state, target_mode)
    return True


def continue_existing_conversation(
    state: MutableMapping[str, Any],
    *,
    from_mode: str,
    to_mode: str,
) -> dict[str, Any]:
    """Option A: Carry existing conversation history & ID into ``to_mode``."""
    init_conversations_state(state)
    source_conv = get_mode_conversation(state, from_mode)
    carried = copy.deepcopy(source_conv)
    carried["mode"] = to_mode
    carried["last_activity"] = _now_str()

    # Keep the existing conversation ID in to_mode and isolate from_mode with a fresh slot
    state["active_conversations"][to_mode] = carried
    state["active_conversations"][from_mode] = create_conversation(from_mode)
    state["pending_mode_switch"] = None
    state["current_screen"] = to_mode
    state["learning_mode"] = to_mode
    state["last_active_mode"] = to_mode
    _apply_mode_reaction(
        state,
        to_mode,
        f"Carried our chat into {to_mode}! Let's keep going.",
    )
    return carried


def start_fresh_conversation(
    state: MutableMapping[str, Any],
    *,
    to_mode: str,
) -> dict[str, Any]:
    """Option B: Start a fresh conversation in ``to_mode`` without deleting saved history."""
    init_conversations_state(state)
    fresh = create_conversation(to_mode)
    state["active_conversations"][to_mode] = fresh
    state["pending_mode_switch"] = None
    state["current_screen"] = to_mode
    state["learning_mode"] = to_mode
    state["last_active_mode"] = to_mode
    _apply_mode_reaction(state, to_mode)
    return fresh


def save_and_switch_conversation(
    state: MutableMapping[str, Any],
    *,
    from_mode: str,
    to_mode: str,
) -> dict[str, Any]:
    """Option C: Save ``from_mode``'s conversation to history and start a fresh ``to_mode`` chat."""
    init_conversations_state(state)
    source_conv = get_mode_conversation(state, from_mode)
    save_conversation_snapshot(state, source_conv)
    state["active_conversations"][from_mode] = create_conversation(from_mode)

    fresh_target = create_conversation(to_mode)
    state["active_conversations"][to_mode] = fresh_target
    state["pending_mode_switch"] = None
    state["current_screen"] = to_mode
    state["learning_mode"] = to_mode
    state["last_active_mode"] = to_mode
    _apply_mode_reaction(state, to_mode)
    return fresh_target


def load_saved_conversation(state: MutableMapping[str, Any], conversation_id: str) -> bool:
    """Restore a previously saved conversation into its mode screen."""
    init_conversations_state(state)
    saved_list: list[dict[str, Any]] = state["saved_conversations"]
    target = next((c for c in saved_list if c["conversation_id"] == conversation_id), None)
    if target is None:
        return False

    mode = target["mode"]
    current_active = get_mode_conversation(state, mode)
    if current_active.get("messages") and current_active["conversation_id"] != conversation_id:
        save_conversation_snapshot(state, current_active)

    state["active_conversations"][mode] = copy.deepcopy(target)
    state["current_screen"] = mode
    state["learning_mode"] = mode
    state["last_active_mode"] = mode
    state["pending_mode_switch"] = None
    _apply_mode_reaction(state, mode, "Welcome back! Ready to continue?")
    return True


def get_total_session_counts(state: MutableMapping[str, Any]) -> dict[str, int]:
    """Aggregate total messages across all active mode conversations in this session."""
    init_conversations_state(state)
    all_msgs: list[dict[str, Any]] = []
    for conv in state["active_conversations"].values():
        all_msgs.extend(conv.get("messages", []))
    user_count = sum(1 for m in all_msgs if m.get("role") == "user")
    assistant_count = sum(1 for m in all_msgs if m.get("role") == "assistant")
    return {
        "total": len(all_msgs),
        "user": user_count,
        "assistant": assistant_count,
    }
