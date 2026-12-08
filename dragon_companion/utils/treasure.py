"""Dragon's Treasure Chest: save, inspect, and remove helpful study explanations."""

from __future__ import annotations

from datetime import datetime
from typing import Any, MutableMapping


def is_message_saved(state: MutableMapping[str, Any], message_id: str) -> bool:
    """Return True if the given message is already saved in the Treasure Chest."""
    return any(item.get("message_id") == message_id for item in state.get("treasure_chest", []))


def save_to_treasure_chest(
    state: MutableMapping[str, Any],
    *,
    message_id: str,
    content: str,
    mode: str,
    title: str | None = None,
) -> bool:
    """Save an assistant response to the Dragon's Treasure Chest.

    Returns:
        True if newly added, False if it was already saved or empty.
    """
    cleaned = content.strip()
    if not cleaned or is_message_saved(state, message_id):
        return False

    first_line = cleaned.splitlines()[0].lstrip("#*-> ").strip()
    derived_title = title or (first_line[:68] + ("..." if len(first_line) > 68 else ""))

    state["treasure_chest"].insert(
        0,
        {
            "message_id": message_id,
            "title": derived_title or "Saved Study Note",
            "content": cleaned,
            "mode": mode,
            "saved_at": datetime.now().strftime("%H:%M"),
        },
    )
    return True


def remove_from_treasure_chest(state: MutableMapping[str, Any], message_id: str) -> bool:
    """Remove an item from the Treasure Chest by its ``message_id``."""
    before = len(state.get("treasure_chest", []))
    state["treasure_chest"] = [
        item for item in state.get("treasure_chest", []) if item.get("message_id") != message_id
    ]
    return len(state["treasure_chest"]) < before
