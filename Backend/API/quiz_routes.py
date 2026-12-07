from fastapi import (
    APIRouter,
    HTTPException
)

from Backend.Schema.quiz_schema import (
    QuizRequest,
    Quiz,
    QuizResult
)

from Backend.Services.quiz_service import (
    generate_quiz
)

from Backend.Services.evaluation_service import (
    evaluate_quiz
)
from Backend.Schema.quiz_schema import (
    QuizSubmission
)

router = APIRouter(
    prefix="/quiz",
    tags=["Quiz"]
)

@router.post(
    "/generate",
    response_model=Quiz
)
def generate(
    request: QuizRequest
):

    try:

        quiz = generate_quiz(
            topic=request.topic,
            difficulty=request.difficulty,
            num_questions=request.num_questions
        )

        return quiz

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
    
@router.post(
    "/evaluate",
    response_model=QuizResult
)
def evaluate(
    submission: QuizSubmission
):

    try:

        user_answers = [

            answer.selected_answer

            for answer

            in submission.answers
        ]

        result = evaluate_quiz(
            submission.quiz,
            user_answers
        )

        return result

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )