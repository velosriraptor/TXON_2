"""Application configuration and constants for Wisp AI."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"

load_dotenv(dotenv_path=BASE_DIR / ".env")

DRAGON_NAME = "Wisp"
APP_BRAND = "Wisp AI"
APP_TITLE = f"{APP_BRAND} — Pocket-Sized Study Companion"
APP_SUBTITLE = "Your living baby sky-blue dragon for study notes, coding, quizzes, and simple explanations."

DEFAULT_GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
FALLBACK_GEMINI_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.8-flash",
]

MAX_HISTORY_MESSAGES = 20
API_TIMEOUT_MS = 30_000

TEMPERATURE_BY_MODE = {
    "Study Buddy": 0.6,
    "Coding Companion": 0.3,
    "Quiz Corner": 0.45,
    "Explain Simply": 0.65,
}


@dataclass(frozen=True)
class LearningModeConfig:
    """Configuration metadata for each independent learning space."""

    name: str
    short_label: str
    icon: str
    prop: str
    tagline: str
    description: str
    badge_color: str
    card_gradient: str
    instruction_focus: str
    welcome_message: str


LEARNING_MODES: dict[str, LearningModeConfig] = {
    "Study Buddy": LearningModeConfig(
        name="Study Buddy",
        short_label="Study Buddy",
        icon="book",
        prop="book",
        tagline="Structured study notes, summaries, and academic clarity",
        description="Build clear study notes, explore academic subjects step by step, and generate summaries or examples.",
        badge_color="#DCEEFF",
        card_gradient="linear-gradient(135deg, #FFFFFF 0%, #E7F2FF 100%)",
        instruction_focus=(
            "Focus on explaining academic concepts clearly, organizing ideas into digestible study notes, "
            "highlighting key takeaways, providing clear summaries and examples, and checking understanding."
        ),
        welcome_message=(
            "Welcome to **Study Buddy**! Tell me any academic subject or topic above, or ask a question below. "
            "I can build structured study notes, summarize tricky chapters, and share clear examples."
        ),
    ),
    "Coding Companion": LearningModeConfig(
        name="Coding Companion",
        short_label="Coding Companion",
        icon="code",
        prop="laptop",
        tagline="Debug, understand, and refine code in any language",
        description="Paste code snippets to debug errors, get line-by-line explanations, or receive clean refactor ideas.",
        badge_color="#E1F4FC",
        card_gradient="linear-gradient(135deg, #FFFFFF 0%, #E3F3FB 100%)",
        instruction_focus=(
            "Focus on programming, debugging, and software design. Show clean, well-commented code snippets, "
            "explain root causes of bugs clearly, and suggest idiomatic improvements without overwhelming jargon."
        ),
        welcome_message=(
            "Welcome to **Coding Companion**! Pick your language, paste code into the workbench to debug, "
            "explain, or improve it, or chat with me directly about programming concepts."
        ),
    ),
    "Quiz Corner": LearningModeConfig(
        name="Quiz Corner",
        short_label="Quiz Corner",
        icon="star",
        prop="star",
        tagline="Interactive multiple-choice quizzes with XP & score tracking",
        description="Choose a topic and difficulty to take interactive multiple-choice quizzes with instant feedback and XP.",
        badge_color="#E9E9FC",
        card_gradient="linear-gradient(135deg, #FFFFFF 0%, #E9ECFF 100%)",
        instruction_focus=(
            "Act as an encouraging quiz coach. Give clear feedback on quiz answers, explain why the correct "
            "option works, and help the learner connect concepts without giving away answers prematurely."
        ),
        welcome_message=(
            "Welcome to **Quiz Corner**! Pick a topic and difficulty to start an interactive multiple-choice "
            "quiz. Answer questions to earn XP, Starlight Stars, and achievements!"
        ),
    ),
    "Explain Simply": LearningModeConfig(
        name="Explain Simply",
        short_label="Explain Simply",
        icon="lightbulb",
        prop="lightbulb",
        tagline="Jargon-free explanations, analogies, and gentle steps",
        description="Turn intimidating concepts into friendly everyday analogies, simple steps, and relatable examples.",
        badge_color="#EDF4FA",
        card_gradient="linear-gradient(135deg, #FFFFFF 0%, #EDF5FF 100%)",
        instruction_focus=(
            "Explain concepts as if to a curious beginner without ever sounding condescending. Replace dense "
            "jargon with everyday analogies, short paragraphs, step-by-step intuition, and mini-examples."
        ),
        welcome_message=(
            "Welcome to **Explain Simply**! Enter any confusing topic and I'll break it down using everyday "
            "analogies, gentle step-by-step explanations, and clear examples."
        ),
    ),
}

STUDY_BUDDY_SUGGESTIONS: list[dict[str, str]] = [
    {
        "label": "Photosynthesis stages",
        "prompt": "Create concise study notes explaining the light-dependent reactions and Calvin cycle in photosynthesis.",
    },
    {
        "label": "Causes of World War I",
        "prompt": "Summarize the main long-term and immediate causes of World War I (MAIN) in clear study points.",
    },
    {
        "label": "Supply & Demand equilibrium",
        "prompt": "Explain how supply and demand curves reach market equilibrium with a real-world example.",
    },
    {
        "label": "DNA vs RNA structure",
        "prompt": "Compare DNA and RNA structure and function in an easy-to-review study table and summary.",
    },
]

CODING_LANGUAGES: list[str] = [
    "Python",
    "JavaScript",
    "TypeScript",
    "Java",
    "C++",
    "SQL",
    "HTML/CSS",
]

QUIZ_PRESET_TOPICS: list[str] = [
    "Python Fundamentals",
    "HTTP & REST APIs",
    "Data Structures & Big-O",
    "SQL & Relational Databases",
    "Cell Biology & Genetics",
    "World Geography & Capitals",
    "Custom Topic...",
]

QUIZ_DIFFICULTIES: list[str] = ["Beginner", "Intermediate", "Challenge"]

EXPLAIN_SIMPLY_STARTERS: list[str] = [
    "How does the internet deliver a webpage?",
    "What is quantum entanglement in plain English?",
    "How does inflation affect everyday prices?",
    "Why do neural networks need training data?",
]

DRAGON_MOODS: dict[str, dict[str, str]] = {
    "idle": {
        "label": "Idle & Exploring",
        "asset": "dragon_happy.svg",
        "default_whisper": "Let's learn something!",
        "accent": "#2CA9E8",
    },
    "happy": {
        "label": "Happy",
        "asset": "dragon_happy.svg",
        "default_whisper": "Welcome back!",
        "accent": "#2CA9E8",
    },
    "curious": {
        "label": "Curious",
        "asset": "dragon_thinking.svg",
        "default_whisper": "Need a little help?",
        "accent": "#4A90E2",
    },
    "thinking": {
        "label": "Thinking",
        "asset": "dragon_thinking.svg",
        "default_whisper": "Hmm, let me think...",
        "accent": "#5A7FD6",
    },
    "sleepy": {
        "label": "Sleepy",
        "asset": "dragon_sleepy.svg",
        "default_whisper": "Resting gently... tap me to wake up!",
        "accent": "#6E85B7",
    },
    "excited": {
        "label": "Excited",
        "asset": "dragon_excited.svg",
        "default_whisper": "Yay! We did it!",
        "accent": "#2E7DD7",
    },
    "surprised": {
        "label": "Surprised",
        "asset": "dragon_excited.svg",
        "default_whisper": "Ooh! Look at that!",
        "accent": "#3B8CEB",
    },
}

WISP_CLICK_MESSAGES: list[str] = [
    "Let's learn something!",
    "Need a little help?",
    "You're doing great!",
    "Yay! We did it!",
    "Hmm, let me think...",
    "Welcome back!",
    "Double-click me to watch me fly!",
    "You can drag me anywhere on screen!",
]


def resolve_gemini_api_key() -> tuple[Optional[str], str]:
    """Resolve the Gemini API key safely from environment variables or Streamlit secrets."""
    env_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not env_key:
        load_dotenv(dotenv_path=BASE_DIR / ".env")
        env_key = os.getenv("GEMINI_API_KEY", "").strip()
    if env_key and env_key != "your_gemini_api_key_here":
        return env_key, "environment"

    try:
        import streamlit as st

        secret_key = str(st.secrets.get("GEMINI_API_KEY", "")).strip()
        if secret_key and secret_key != "your_gemini_api_key_here":
            return secret_key, "streamlit_secrets"
    except Exception:
        pass

    return None, "missing"
