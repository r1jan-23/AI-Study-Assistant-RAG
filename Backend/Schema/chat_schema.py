from pydantic import BaseModel
from typing import Literal, List, Dict, Any

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    question: str

    mode: Literal[
        "normal",
        "beginner",
        "interview",
        "exam"
    ] = "normal"

    chat_history: List[
        ChatMessage
    ] = []


class ChatResponse(BaseModel):

    answer: str

    sources: List[Dict[str, Any]]

    standalone_question: str