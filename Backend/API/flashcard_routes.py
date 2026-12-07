from fastapi import (
    APIRouter,
    HTTPException
)

from Backend.Services.flashcard_service import (
    generate_flashcards
)

from Backend.Schema.flashcard_schema import (
    FlashcardResponse,
    FlashcardRequest
)

router = APIRouter(
    prefix="/flashcards",
    tags=["Flashcards"]
)

@router.post(
    "/generate",
    response_model=FlashcardResponse
)
def generate(
    request: FlashcardRequest
):
    try:
        return generate_flashcards(
            topic=request.topic,
            num_flashcards=request.num_flashcards
        )
    except Exception as e:

        import traceback

        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
