"""Quiz Corner screen: interactive MCQ quiz generator, evaluator, score tracker, and XP rewards."""

from __future__ import annotations

import streamlit as st

from config import DRAGON_NAME, QUIZ_DIFFICULTIES, QUIZ_PRESET_TOPICS
from utils.gamification import record_quiz_corner_progress
from utils.gemini_client import generate_mcq_quiz
from views.shared_chat import (
    execute_mode_turn,
    render_mode_chat_stream,
    render_mode_topbar,
    update_hero_live,
)

MODE_NAME = "Quiz Corner"


def _reset_quiz_state() -> None:
    st.session_state["quiz_state"] = {
        "active": False,
        "topic": "",
        "difficulty": "Beginner",
        "questions": [],
        "current_index": 0,
        "score": 0,
        "answers": {},
        "completed": False,
    }


def render_quiz_corner_screen(hero_slot) -> None:
    """Render the interactive Quiz Corner workspace."""
    render_mode_topbar(MODE_NAME)
    qstate = st.session_state["quiz_state"]

    # Setup card when no active quiz or completed
    if not qstate.get("active") and not qstate.get("completed"):
        with st.container(border=True):
            st.markdown("#### Configure Your Quiz")
            c1, c2, c3 = st.columns([2, 1.2, 1])
            with c1:
                preset = st.selectbox("Select topic", options=QUIZ_PRESET_TOPICS, key="qc_preset_topic")
            with c2:
                difficulty = st.selectbox("Difficulty", options=QUIZ_DIFFICULTIES, key="qc_difficulty")
            with c3:
                num_q = st.selectbox("Questions", options=[3, 5], index=0, key="qc_num_q")

            custom_topic = ""
            if preset == "Custom Topic...":
                custom_topic = st.text_input(
                    "Enter custom quiz topic",
                    placeholder="e.g., Linear Algebra, Machine Learning Basics, Organic Chemistry...",
                    key="qc_custom_topic",
                )

            chosen_topic = custom_topic.strip() if preset == "Custom Topic..." else preset

            if st.button("Start Quiz", key="qc_start_btn", type="primary"):
                if not chosen_topic:
                    st.session_state["last_error"] = "Please enter a custom quiz topic to begin."
                    st.rerun()

                st.session_state["last_error"] = None
                st.session_state["dragon_mood"] = "thinking"
                update_hero_live(
                    hero_slot,
                    mood="thinking",
                    whisper=f"Crafting a {difficulty} quiz on {chosen_topic}!",
                )
                with st.spinner(f"{DRAGON_NAME} is preparing your {chosen_topic} quiz..."):
                    res = generate_mcq_quiz(
                        topic=chosen_topic,
                        difficulty=difficulty,
                        num_questions=int(num_q),
                        model=st.session_state["selected_model"],
                    )

                if not res.ok:
                    st.session_state["dragon_mood"] = "idle"
                    st.session_state["last_error"] = res.error_message
                    st.rerun()

                st.session_state["quiz_state"] = {
                    "active": True,
                    "topic": chosen_topic,
                    "difficulty": difficulty,
                    "questions": res.questions,
                    "current_index": 0,
                    "score": 0,
                    "answers": {},
                    "completed": False,
                }
                st.session_state["dragon_mood"] = "happy"
                st.session_state["dragon_whisper"] = (
                    f"Quiz ready! Let's tackle {chosen_topic} ({difficulty})."
                )
                st.rerun()

    # Active MCQ Question Screen
    elif qstate.get("active") and not qstate.get("completed"):
        questions = qstate["questions"]
        idx = qstate["current_index"]
        total = len(questions)
        current_q = questions[idx]
        answered_info = qstate["answers"].get(str(idx))

        with st.container(border=True):
            top1, top2 = st.columns([3, 1])
            with top1:
                st.markdown(f"**{qstate['topic']}** · {qstate['difficulty']}")
            with top2:
                st.markdown(f"**Score: {qstate['score']} / {total}**")

            st.progress((idx + (1 if answered_info else 0)) / max(1, total))
            st.markdown(f"##### Question {idx + 1} of {total}")
            st.markdown(current_q["question"])

            selected_idx = st.radio(
                "Choose your answer:",
                options=list(range(4)),
                format_func=lambda i: current_q["options"][i],
                index=answered_info["selected"] if answered_info else 0,
                disabled=answered_info is not None,
                key=f"qc_radio_{idx}",
            )

            if answered_info is None:
                if st.button("Submit Answer", key=f"qc_submit_{idx}", type="primary"):
                    is_correct = selected_idx == current_q["correct_index"]
                    if is_correct:
                        qstate["score"] += 1
                    is_last = idx + 1 >= total
                    qstate["answers"][str(idx)] = {
                        "selected": selected_idx,
                        "is_correct": is_correct,
                    }

                    xp_res = record_quiz_corner_progress(
                        st.session_state,
                        is_correct=is_correct,
                        quiz_completed=is_last,
                    )
                    if is_correct or is_last:
                        st.session_state["dragon_mood"] = "excited"
                    else:
                        st.session_state["dragon_mood"] = "happy"

                    st.session_state["dragon_whisper"] = (
                        f"Spot on! +{xp_res['xp_gained']} XP!"
                        if is_correct
                        else f"Good effort! Review the explanation (+{xp_res['xp_gained']} XP)."
                    )
                    st.rerun()
            else:
                correct_text = current_q["options"][current_q["correct_index"]]
                if answered_info["is_correct"]:
                    st.success(f"Correct! {current_q['explanation']}")
                else:
                    st.warning(
                        f"Not quite — the correct answer is **{correct_text}**.  \n"
                        f"{current_q['explanation']}"
                    )

                next_label = "Finish Quiz" if idx + 1 >= total else "Next Question →"
                if st.button(next_label, key=f"qc_next_{idx}", type="primary"):
                    if idx + 1 >= total:
                        qstate["active"] = False
                        qstate["completed"] = True
                        st.session_state["dragon_mood"] = "excited"
                        st.session_state["dragon_whisper"] = (
                            f"Quiz complete! You scored {qstate['score']} / {total}!"
                        )
                    else:
                        qstate["current_index"] += 1
                        st.session_state["dragon_mood"] = "idle"
                    st.rerun()

    # Quiz Completion Screen
    elif qstate.get("completed"):
        total = len(qstate["questions"])
        score = qstate["score"]
        pct = int(round((score / max(1, total)) * 100))

        with st.container(border=True):
            st.markdown("### Quiz Complete!")
            st.markdown(
                f"**Topic:** {qstate['topic']} ({qstate['difficulty']})  \n"
                f"**Final Score:** {score} / {total} ({pct}%)"
            )
            st.progress(score / max(1, total))
            if pct >= 80:
                st.success(f"{DRAGON_NAME} is thrilled! Stellar mastery on {qstate['topic']}.")
            elif pct >= 50:
                st.info(f"Solid progress! Ask {DRAGON_NAME} below to review any tricky points.")
            else:
                st.info("Great practice run—every missed question is a stepping stone!")

            c1, c2 = st.columns(2)
            with c1:
                if st.button("Take Another Quiz", key="qc_play_again", type="primary", use_container_width=True):
                    _reset_quiz_state()
                    st.session_state["dragon_mood"] = "idle"
                    st.rerun()
            with c2:
                if st.button("Review Weak Spots with Wisp", key="qc_review_btn", use_container_width=True):
                    missed = [
                        q["question"]
                        for i, q in enumerate(qstate["questions"])
                        if not qstate["answers"].get(str(i), {}).get("is_correct")
                    ]
                    if missed:
                        prompt = (
                            f"I just finished a {qstate['topic']} quiz. Can you briefly review these questions "
                            "with me so I understand them deeply?\n- " + "\n- ".join(missed)
                        )
                    else:
                        prompt = (
                            f"I scored 100% on my {qstate['topic']} quiz! Share one deeper bonus insight on this topic."
                        )
                    st.session_state["pending_prompt"] = {
                        "mode": MODE_NAME,
                        "action_id": "quiz_review",
                        "prompt": prompt,
                    }
                    _reset_quiz_state()
                    st.rerun()

    st.divider()
    st.markdown(f"**Discuss Quiz Topics with {DRAGON_NAME}**")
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
        f"Ask {DRAGON_NAME} to explain a quiz concept...",
        key="qc_chat_input",
    )
    if user_input is not None:
        if not user_input.strip():
            st.session_state["last_error"] = f"Please enter a question for {DRAGON_NAME}."
            st.rerun()
        execute_mode_turn(
            mode_name=MODE_NAME,
            user_text=user_input,
            hero_slot=hero_slot,
        )
        st.rerun()
