"""Official Google Gen AI SDK client wrapper with caching, quiz generation, and error handling."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Optional

from google import genai
from google.genai import errors as genai_errors
from google.genai import types

from config import (
    API_TIMEOUT_MS,
    DEFAULT_GEMINI_MODEL,
    DRAGON_NAME,
    TEMPERATURE_BY_MODE,
    resolve_gemini_api_key,
)
from utils.memory import build_gemini_contents
from utils.prompts import build_system_instruction


@dataclass(frozen=True)
class GeminiReply:
    """Structured result returned by ``generate_companion_reply``."""

    ok: bool
    text: str = ""
    error_type: str = ""
    error_message: str = ""


@dataclass(frozen=True)
class QuizGenerationResult:
    """Structured MCQ batch returned by ``generate_mcq_quiz``."""

    ok: bool
    questions: list[dict[str, Any]]
    error_message: str = ""


def _build_genai_client(api_key: str) -> genai.Client:
    """Create a configured Google Gen AI client with bounded HTTP timeout."""
    return genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(timeout=API_TIMEOUT_MS),
    )


def create_genai_client(api_key: str) -> genai.Client:
    """Return a cached stateless ``genai.Client`` per API key when inside Streamlit."""
    try:
        import streamlit as st

        @st.cache_resource(show_spinner=False)
        def _cached_client(key: str) -> genai.Client:
            return _build_genai_client(key)

        return _cached_client(api_key)
    except Exception:
        return _build_genai_client(api_key)


def _classify_api_error(exc: genai_errors.APIError) -> tuple[str, str]:
    """Map a Google Gen AI ``APIError`` to a user-friendly error category and message."""
    code = getattr(exc, "code", None)
    raw = str(exc).lower()

    if code in (401, 403) or "api_key_invalid" in raw or "api key not valid" in raw or "permission_denied" in raw:
        return (
            "invalid_api_key",
            "Your Gemini API key appears invalid or lacks permission. "
            "Please double-check `GEMINI_API_KEY` in your `.env` file or Streamlit Secrets.",
        )

    if code == 429 or "resource_exhausted" in raw or "quota" in raw or "rate" in raw:
        return (
            "rate_limit",
            f"{DRAGON_NAME} hit a temporary Gemini rate limit. Please wait a few seconds and try again.",
        )

    if code == 404 or "not found" in raw:
        return (
            "model_not_found",
            "The selected Gemini model could not be reached. Try switching the model in the sidebar settings.",
        )

    if code in (500, 502, 503, 504):
        return (
            "server_error",
            "Gemini's servers are temporarily busy. Please try sending your message again in a moment.",
        )

    return (
        "api_error",
        "Something went wrong while contacting Gemini. Please check your configuration and try again.",
    )


def _resolve_client_or_error(
    api_key: Optional[str] = None,
    client: Optional[Any] = None,
) -> tuple[Optional[Any], str, str]:
    if client is not None:
        return client, "", ""

    resolved_key = api_key
    if not resolved_key:
        resolved_key, _ = resolve_gemini_api_key()
    if not resolved_key:
        return (
            None,
            "missing_api_key",
            (
                f"No Gemini API key was found. Add `GEMINI_API_KEY` to a local `.env` file "
                f"or Streamlit Secrets to wake {DRAGON_NAME} up."
            ),
        )
    try:
        return create_genai_client(resolved_key), "", ""
    except Exception:
        return (
            None,
            "invalid_api_key",
            "Could not initialize the Gemini client. Please verify your API key.",
        )


def generate_companion_reply(
    messages: list[dict[str, Any]],
    mode: str,
    *,
    pending_quiz: bool = False,
    model: str = DEFAULT_GEMINI_MODEL,
    api_key: Optional[str] = None,
    client: Optional[Any] = None,
) -> GeminiReply:
    """Send the active conversation history + system prompt to Gemini and return a safe reply."""
    if not messages or not any(m.get("role") == "user" and m.get("content", "").strip() for m in messages):
        return GeminiReply(
            ok=False,
            error_type="empty_input",
            error_message=f"Please type a question or message for {DRAGON_NAME} before sending.",
        )

    latest_user = next((m for m in reversed(messages) if m.get("role") == "user"), None)
    if not latest_user or not latest_user.get("content", "").strip():
        return GeminiReply(
            ok=False,
            error_type="empty_input",
            error_message=f"Your message looks empty. Ask {DRAGON_NAME} anything to get started!",
        )

    contents = build_gemini_contents(messages)
    if not contents:
        return GeminiReply(
            ok=False,
            error_type="empty_input",
            error_message=f"Please enter a non-empty message for {DRAGON_NAME}.",
        )

    resolved_client, err_type, err_msg = _resolve_client_or_error(api_key=api_key, client=client)
    if resolved_client is None:
        return GeminiReply(ok=False, error_type=err_type, error_message=err_msg)

    system_instruction = build_system_instruction(mode=mode, pending_quiz=pending_quiz)
    temperature = TEMPERATURE_BY_MODE.get(mode, 0.6)

    config = types.GenerateContentConfig(
        system_instruction=system_instruction,
        temperature=temperature,
    )

    try:
        response = resolved_client.models.generate_content(
            model=model,
            contents=contents,
            config=config,
        )
    except genai_errors.APIError as exc:
        err_type, err_msg = _classify_api_error(exc)
        return GeminiReply(ok=False, error_type=err_type, error_message=err_msg)
    except (ConnectionError, TimeoutError, OSError):
        return GeminiReply(
            ok=False,
            error_type="connection_error",
            error_message=(
                f"{DRAGON_NAME} couldn't reach the Gemini API because of a network or timeout issue. "
                "Check your internet connection and try again."
            ),
        )
    except Exception as exc:
        raw = str(exc).lower()
        if any(token in raw for token in ("connect", "timeout", "timed out", "dns", "ssl", "network", "socket")):
            return GeminiReply(
                ok=False,
                error_type="connection_error",
                error_message="A network timeout interrupted the connection to Gemini. Please try again in a moment.",
            )
        return GeminiReply(
            ok=False,
            error_type="unexpected_error",
            error_message=f"{DRAGON_NAME} ran into an unexpected hiccup while generating a reply. Please try again.",
        )

    reply_text = (getattr(response, "text", None) or "").strip()
    if not reply_text:
        return GeminiReply(
            ok=False,
            error_type="empty_response",
            error_message=(
                f"Gemini returned an empty response for that prompt. "
                f"Try rephrasing your question slightly and {DRAGON_NAME} will try again."
            ),
        )

    return GeminiReply(ok=True, text=reply_text)


def generate_mcq_quiz(
    *,
    topic: str,
    difficulty: str,
    num_questions: int = 4,
    model: str = DEFAULT_GEMINI_MODEL,
    api_key: Optional[str] = None,
    client: Optional[Any] = None,
) -> QuizGenerationResult:
    """Generate structured multiple-choice questions for Quiz Corner using Gemini."""
    cleaned_topic = topic.strip()
    if not cleaned_topic:
        return QuizGenerationResult(
            ok=False,
            questions=[],
            error_message="Please enter a topic before starting the quiz.",
        )

    resolved_client, _, err_msg = _resolve_client_or_error(api_key=api_key, client=client)
    if resolved_client is None:
        return QuizGenerationResult(ok=False, questions=[], error_message=err_msg)

    prompt = (
        f"Generate exactly {num_questions} accurate, clear multiple-choice questions on '{cleaned_topic}' "
        f"at '{difficulty}' difficulty level.\n"
        "Return ONLY valid JSON matching this schema:\n"
        '{"questions": [{"question": "...", "options": ["...", "...", "...", "..."], '
        '"correct_index": 0, "explanation": "..."}]}\n'
        "Rules: 4 distinct options per question, correct_index is 0..3, concise educational explanation."
    )

    config = types.GenerateContentConfig(
        system_instruction=build_system_instruction("Quiz Corner", pending_quiz=False),
        temperature=0.4,
        response_mime_type="application/json",
    )

    try:
        response = resolved_client.models.generate_content(
            model=model,
            contents=prompt,
            config=config,
        )
    except genai_errors.APIError as exc:
        _, msg = _classify_api_error(exc)
        return QuizGenerationResult(ok=False, questions=[], error_message=msg)
    except Exception:
        return QuizGenerationResult(
            ok=False,
            questions=[],
            error_message=f"{DRAGON_NAME} couldn't generate the quiz right now. Please try again.",
        )

    raw_text = (getattr(response, "text", None) or "").strip()
    if raw_text.startswith("```"):
        raw_text = raw_text.strip("`").lstrip("json").strip()

    try:
        parsed = json.loads(raw_text)
        raw_questions = parsed.get("questions", parsed if isinstance(parsed, list) else [])
        validated: list[dict[str, Any]] = []
        for q in raw_questions:
            options = q.get("options", [])
            correct_idx = int(q.get("correct_index", 0))
            if (
                isinstance(q.get("question"), str)
                and isinstance(options, list)
                and len(options) == 4
                and 0 <= correct_idx < 4
            ):
                validated.append(
                    {
                        "question": q["question"].strip(),
                        "options": [str(opt).strip() for opt in options],
                        "correct_index": correct_idx,
                        "explanation": str(q.get("explanation", "")).strip(),
                    }
                )
        if not validated:
            raise ValueError("Empty validated question list")
        return QuizGenerationResult(ok=True, questions=validated)
    except Exception:
        return QuizGenerationResult(
            ok=False,
            questions=[],
            error_message="Gemini returned an unexpected quiz format. Please click Start Quiz to try again.",
        )
