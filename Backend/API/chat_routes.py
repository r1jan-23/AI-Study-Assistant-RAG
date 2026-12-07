from fastapi import (
    APIRouter,
    HTTPException
)

from Backend.Schema.chat_schema import (
    ChatRequest,
    ChatResponse
)

from Backend.Services.learn_service import (
    ask_question
)

router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


@router.post(
    "/",
    response_model=ChatResponse
)
def chat(
    request: ChatRequest
):

    try:

        result = ask_question(
            question=request.question,
            chat_history=request.chat_history,
            mode=request.mode
        )

        return ChatResponse(
            answer=result["answer"],
            sources=result["sources"],
            standalone_question=result["standalone_question"]
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )