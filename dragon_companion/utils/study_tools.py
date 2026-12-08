"""Study tools: Pomodoro/break timer and conversation Markdown export."""

from __future__ import annotations

import time
from datetime import datetime
from typing import Any, MutableMapping

from config import DRAGON_NAME


def configure_timer(
    state: MutableMapping[str, Any],
    *,
    minutes: int,
    is_break: bool,
) -> None:
    """Set timer duration and pause until the user starts it."""
    seconds = max(60, int(minutes) * 60)
    state["timer_duration_sec"] = seconds
    state["timer_remaining_sec"] = seconds
    state["timer_running"] = False
    state["timer_last_tick"] = None
    state["timer_is_break"] = is_break


def start_timer(state: MutableMapping[str, Any], now: float | None = None) -> None:
    """Start or resume the study/break timer."""
    if state.get("timer_remaining_sec", 0) <= 0:
        state["timer_remaining_sec"] = state.get("timer_duration_sec", 25 * 60)
    state["timer_running"] = True
    state["timer_last_tick"] = now if now is not None else time.time()


def pause_timer(state: MutableMapping[str, Any], now: float | None = None) -> None:
    """Sync remaining seconds and pause the timer."""
    sync_timer(state, now=now)
    state["timer_running"] = False
    state["timer_last_tick"] = None


def reset_timer(state: MutableMapping[str, Any]) -> None:
    """Reset the timer back to its configured duration."""
    state["timer_remaining_sec"] = state.get("timer_duration_sec", 25 * 60)
    state["timer_running"] = False
    state["timer_last_tick"] = None


def sync_timer(state: MutableMapping[str, Any], now: float | None = None) -> bool:
    """Advance the countdown based on elapsed wall-clock time.

    Returns:
        True if the timer just reached zero during this sync.
    """
    if not state.get("timer_running"):
        return False

    current = now if now is not None else time.time()
    last = state.get("timer_last_tick")
    if last is None:
        state["timer_last_tick"] = current
        return False

    elapsed = max(0.0, current - float(last))
    remaining = max(0.0, float(state.get("timer_remaining_sec", 0)) - elapsed)
    state["timer_remaining_sec"] = int(round(remaining))
    state["timer_last_tick"] = current

    if state["timer_remaining_sec"] <= 0:
        state["timer_remaining_sec"] = 0
        state["timer_running"] = False
        state["timer_last_tick"] = None
        return True
    return False


def format_mmss(total_seconds: int) -> str:
    """Format seconds as ``MM:SS``."""
    safe = max(0, int(total_seconds))
    mins, secs = divmod(safe, 60)
    return f"{mins:02d}:{secs:02d}"


def export_conversation_markdown(messages: list[dict[str, Any]]) -> str:
    """Export the active session conversation as a clean Markdown study transcript."""
    exported_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        f"# {DRAGON_NAME} Study Session Notes",
        f"*Exported on {exported_at} (Temporary Session Transcript)*",
        "",
        "---",
        "",
    ]

    for msg in messages:
        speaker = "You" if msg.get("role") == "user" else DRAGON_NAME
        timestamp = msg.get("timestamp", "")
        mode = msg.get("mode", "")
        meta = " | ".join(part for part in [mode, timestamp] if part)
        header = f"### {speaker}" + (f" ({meta})" if meta else "")
        lines.append(header)
        lines.append("")
        lines.append(msg.get("content", "").strip())
        lines.append("")

    return "\n".join(lines).strip() + "\n"
