# Frontend/api.py

import os
from typing import Any, Dict, List, Optional

import requests


API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
TIMEOUT_SECONDS = 120


class APIError(Exception):
    """Raised when the backend API request fails."""


def _request(method: str, path: str, **kwargs) -> Any:
    url = f"{API_BASE_URL}{path}"

    try:
        response = requests.request(
            method=method,
            url=url,
            timeout=TIMEOUT_SECONDS,
            **kwargs,
        )
        response.raise_for_status()

        if not response.content:
            return None

        return response.json()

    except requests.exceptions.HTTPError as exc:
        detail = "API request failed."

        try:
            payload = response.json()
            detail = payload.get("detail", detail)
        except Exception:
            detail = response.text or detail

        raise APIError(detail) from exc

    except requests.exceptions.RequestException as exc:
        raise APIError("Could not connect to backend API.") from exc


def upload_pdf(file) -> Dict[str, Any]:
    files = {
        "file": (
            file.name,
            file.getvalue(),
            "application/pdf",
        )
    }

    return _request("POST", "/upload", files=files)


def send_chat_message(
    question: str,
    mode: str,
    chat_history: List[Dict[str, str]],
) -> Dict[str, Any]:
    payload = {
        "question": question,
        "mode": mode,
        "chat_history": chat_history,
    }

    return _request("POST", "/chat", json=payload)


def generate_quiz(
    topic: Optional[str],
    difficulty: str,
    num_questions: int,
) -> Dict[str, Any]:
    payload = {
        "topic": topic.strip() if topic and topic.strip() else None,
        "difficulty": difficulty,
        "num_questions": num_questions,
    }

    return _request("POST", "/quiz/generate", json=payload)


def evaluate_quiz(
    quiz: Dict[str, Any],
    answers: List[Dict[str, Any]],
) -> Dict[str, Any]:
    payload = {
        "quiz": quiz,
        "answers": answers,
    }

    return _request("POST", "/quiz/evaluate", json=payload)


def get_analysis(quiz_result: Dict[str, Any]) -> Dict[str, Any]:
    return _request("POST", "/analysis", json=quiz_result)

def generate_flashcards(
    topic: Optional[str],
    num_flashcards: int,
) -> Dict[str, Any]:

    payload = {
        "topic": topic.strip() if topic and topic.strip() else None,
        "num_flashcards": num_flashcards,
    }

    return _request(
        "POST",
        "/flashcards/generate",
        json=payload,
    )