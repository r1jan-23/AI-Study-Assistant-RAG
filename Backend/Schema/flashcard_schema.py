from pydantic import BaseModel

class Flashcard(BaseModel):
    question: str
    answer: str
    topic: str


class FlashcardResponse(BaseModel):
    flashcards: list[Flashcard]

class FlashcardRequest(BaseModel):

    topic: str | None = None

    num_flashcards: int = 10