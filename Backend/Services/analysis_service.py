from dotenv import load_dotenv
load_dotenv(override=True)
import os
from Backend.Services.prompts import ANALYSIS_PROMPT
from Backend.Schema.analysis_schema import AnalysisResponse
from Backend.Services.quiz_service import extract_json
import json
HF_TOKEN = os.getenv("HF_TOKEN") or os.getenv("HUGGINGFACEHUB_API_TOKEN")
from langchain_huggingface import (
    HuggingFaceEndpoint,
    ChatHuggingFace
)


def generate_analysis(
    quiz_result
) -> AnalysisResponse:

    llm = HuggingFaceEndpoint(
        repo_id="openai/gpt-oss-120b",
        task="text-generation",
        huggingfacehub_api_token=HF_TOKEN,
        timeout=120
    )
    model = ChatHuggingFace(llm = llm)

    prompt = ANALYSIS_PROMPT.format(

        score=quiz_result.score,

        total=quiz_result.total,

        percentage=quiz_result.percentage,

        weak_topics=quiz_result.weak_topics
    )

    response = model.invoke(
        prompt
    )

    content = response.content

    json_text = extract_json(
        content
    )

    analysis_dict = json.loads(
        json_text
    )

    return AnalysisResponse(

        performance_summary=
            analysis_dict[
                "performance_summary"
            ],

        priority_topics=
            analysis_dict[
                "priority_topics"
            ],

        revision_plan=
            analysis_dict[
                "revision_plan"
            ]
    )


if __name__ == "__main__":

    from Backend.Schema.quiz_schema import (
        QuizResult
    )

    result = QuizResult(
        score=7,
        total=10,
        percentage=70,
        weak_topics={
            "BCNF": 2,
            "3NF": 1
        },
        question_results=[]
    )

    analysis = generate_analysis(
        result
    )

    print(
        analysis
    )