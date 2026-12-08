"""Meaningful gamification: XP, star collection, ranks, and achievements."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, MutableMapping

XP_PER_STAR = 50

XP_EXCHANGE = 10
XP_QUICK_ACTION = 10
XP_QUIZ_QUESTION_ANSWERED = 15
XP_QUIZ_COMPLETED = 25
XP_FIRST_TREASURE = 10

RANKS: list[tuple[int, str]] = [
    (0, "Sky Hatchling"),
    (50, "Cloudbound Drake"),
    (125, "Scroll Keeper"),
    (225, "Starlight Scholar"),
    (350, "Azure Archdragon"),
]


@dataclass(frozen=True)
class AchievementDef:
    """Definition of a study achievement."""

    id: str
    title: str
    description: str


ACHIEVEMENTS: list[AchievementDef] = [
    AchievementDef(
        id="first_spark",
        title="First Spark",
        description="Complete your first real learning exchange with Wisp.",
    ),
    AchievementDef(
        id="curiosity_streak",
        title="Curiosity Streak",
        description="Complete 5 learning exchanges in an active session.",
    ),
    AchievementDef(
        id="quiz_challenger",
        title="Quiz Challenger",
        description="Complete your first quiz challenge with Wisp.",
    ),
    AchievementDef(
        id="quiz_ace",
        title="Quiz Ace",
        description="Complete 3 quizzes in one session.",
    ),
    AchievementDef(
        id="code_whisperer",
        title="Code Whisperer",
        description="Complete a programming or debugging exchange in Coding Companion.",
    ),
    AchievementDef(
        id="hoard_starter",
        title="Hoard Starter",
        description="Save a helpful study note to Wisp's Treasure Chest.",
    ),
]


def get_rank_and_progress(xp: int) -> dict[str, Any]:
    """Compute current rank, stars earned, and progress toward the next star."""
    safe_xp = max(0, int(xp))
    stars = safe_xp // XP_PER_STAR
    xp_in_star = safe_xp % XP_PER_STAR
    star_progress = xp_in_star / XP_PER_STAR

    current_rank = RANKS[0][1]
    next_rank_xp: int | None = None
    for idx, (threshold, name) in enumerate(RANKS):
        if safe_xp >= threshold:
            current_rank = name
            next_rank_xp = RANKS[idx + 1][0] if idx + 1 < len(RANKS) else None

    return {
        "xp": safe_xp,
        "stars": stars,
        "xp_in_star": xp_in_star,
        "xp_to_next_star": XP_PER_STAR - xp_in_star,
        "star_progress": star_progress,
        "rank": current_rank,
        "next_rank_xp": next_rank_xp,
    }


def _unlock_achievements(state: MutableMapping[str, Any]) -> list[AchievementDef]:
    """Evaluate stats and unlock any newly earned achievements."""
    stats = state["stats"]
    unlocked_ids: list[str] = state["achievements"]
    newly_unlocked: list[AchievementDef] = []

    checks = {
        "first_spark": stats.get("exchanges_completed", 0) >= 1,
        "curiosity_streak": stats.get("exchanges_completed", 0) >= 5,
        "quiz_challenger": stats.get("quizzes_completed", 0) >= 1,
        "quiz_ace": stats.get("quizzes_completed", 0) >= 3,
        "code_whisperer": stats.get("coding_completed", 0) >= 1,
        "hoard_starter": stats.get("treasures_saved", 0) >= 1,
    }

    for ach in ACHIEVEMENTS:
        if checks.get(ach.id) and ach.id not in unlocked_ids:
            unlocked_ids.append(ach.id)
            newly_unlocked.append(ach)

    return newly_unlocked


def record_completed_exchange(
    state: MutableMapping[str, Any],
    *,
    mode: str,
    action_id: str | None = None,
    was_quiz_answer: bool = False,
) -> dict[str, Any]:
    """Award XP and achievements strictly for completed learning activities."""
    stats = state["stats"]
    xp_gained = 0

    if was_quiz_answer:
        xp_gained = XP_QUIZ_COMPLETED
        stats["quizzes_completed"] = stats.get("quizzes_completed", 0) + 1
    elif action_id in {"quiz", "hint"}:
        xp_gained = 0
    elif action_id is not None:
        xp_gained = XP_QUICK_ACTION
        stats["quick_actions_completed"] = stats.get("quick_actions_completed", 0) + 1
    else:
        xp_gained = XP_EXCHANGE

    stats["exchanges_completed"] = stats.get("exchanges_completed", 0) + 1
    if mode == "Coding Companion" and action_id not in {"quiz", "hint"}:
        stats["coding_completed"] = stats.get("coding_completed", 0) + 1

    prev_stars = state["xp"] // XP_PER_STAR
    state["xp"] += xp_gained
    new_stars = state["xp"] // XP_PER_STAR

    newly_unlocked = _unlock_achievements(state)
    return {
        "xp_gained": xp_gained,
        "earned_star": new_stars > prev_stars,
        "newly_unlocked": newly_unlocked,
    }


def record_quiz_corner_progress(
    state: MutableMapping[str, Any],
    *,
    is_correct: bool,
    quiz_completed: bool,
) -> dict[str, Any]:
    """Award XP for answering MCQ questions and completing a Quiz Corner session."""
    stats = state["stats"]
    xp_gained = XP_QUIZ_QUESTION_ANSWERED if is_correct else 5
    stats["quiz_questions_answered"] = stats.get("quiz_questions_answered", 0) + 1

    if quiz_completed:
        xp_gained += XP_QUIZ_COMPLETED
        stats["quizzes_completed"] = stats.get("quizzes_completed", 0) + 1

    prev_stars = state["xp"] // XP_PER_STAR
    state["xp"] += xp_gained
    new_stars = state["xp"] // XP_PER_STAR
    newly_unlocked = _unlock_achievements(state)
    return {
        "xp_gained": xp_gained,
        "earned_star": new_stars > prev_stars,
        "newly_unlocked": newly_unlocked,
    }


def record_treasure_saved(state: MutableMapping[str, Any], message_id: str) -> list[AchievementDef]:
    """Record a saved treasure once per unique message ID to prevent XP farming."""
    awarded_ids: list[str] = state["awarded_treasure_msg_ids"]
    if message_id in awarded_ids:
        return []

    awarded_ids.append(message_id)
    first_save = state["stats"].get("treasures_saved", 0) == 0
    state["stats"]["treasures_saved"] = state["stats"].get("treasures_saved", 0) + 1
    if first_save:
        state["xp"] += XP_FIRST_TREASURE

    return _unlock_achievements(state)
