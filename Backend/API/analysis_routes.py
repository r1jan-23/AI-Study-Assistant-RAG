from fastapi import (
    APIRouter,
    HTTPException
)

from Backend.Schema.quiz_schema import (
    QuizResult
)

from Backend.Schema.analysis_schema import (
    AnalysisResponse
)

from Backend.Services.analysis_service import (
    generate_analysis
)

router = APIRouter(
    prefix="/analysis",
    tags=["Analysis"]
)

@router.post(
    "/",
    response_model=AnalysisResponse
)
def analyze(
    quiz_result: QuizResult
):

    try:

        analysis = generate_analysis(
            quiz_result
        )

        return analysis

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )