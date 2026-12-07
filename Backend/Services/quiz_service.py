from dotenv import load_dotenv
load_dotenv(override=True)
import os
HF_TOKEN = os.getenv("HF_TOKEN") or os.getenv("HUGGINGFACEHUB_API_TOKEN")
from Backend.Services.retrieval_service import (
    load_vectorstore,
    create_retriever,
    retrieve_documents,
    format_docs,
) 
from Backend.Schema.quiz_schema import Quiz
from Backend.Services.prompts import QUIZ_PROMPT

from typing import List, Literal, Optional
import json
from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace
import re

vectorstore = load_vectorstore()

retriever = create_retriever(
    vectorstore
)
llm = HuggingFaceEndpoint(
        repo_id="deepseek-ai/DeepSeek-V3",
        task="text-generation",
        max_new_tokens=9999
    )
model = ChatHuggingFace(llm = llm)


def retrieve_quiz_context(
    topic: Optional[str]
):
    """
    Returns relevant documents for quiz generation.
    """
    
    if topic and topic.strip():

        docs = retrieve_documents(topic, retriever)

    else:
        docs = retrieve_documents(
            "important concepts definitions formulas key topics", retriever
        )

    return docs

def format_context(
    docs
) -> str:

    return "\n\n".join(
        doc.page_content
        for doc in docs
    )

def extract_json(text):

    match = re.search(
        r"\{[\s\S]*\}",
        text
    )

    if not match:
        raise ValueError("No JSON found")

    return match.group()

def generate_quiz(
    topic: Optional[str],
    difficulty: str,
    num_questions: int
) -> Quiz:

    # STEP 1: Retrieve relevant docs

    docs = retrieve_quiz_context(
        topic=topic
    )

    # STEP 2: Convert docs -> context string

    context = format_context(docs)

    # STEP 3: Handle topic display

    topic_text = (
        topic
        if topic and topic.strip()
        else "Entire Study Material"
    )

    # STEP 4: Create prompt

    prompt = QUIZ_PROMPT.format(
        topic_text=topic_text,
        difficulty=difficulty,
        num_questions=num_questions,
        context=context
    )

    # STEP 5: Call DeepSeek

    response = model.invoke(prompt)
    print("\n===== RAW RESPONSE =====\n")
    print(response.content)
    print(len(response.content))
    # STEP 6: Parse JSON

    try:
        raw_json = extract_json(
            response.content
        )
        quiz_dict = json.loads(
            raw_json
        )

        quiz = Quiz.model_validate(
            quiz_dict
        )

        return quiz

    except Exception as e:

        raise ValueError(
            f"Quiz generation failed: {e}"
        )

if __name__ == "__main__":

    quiz = generate_quiz(
        topic="Graphs in DSA",
        difficulty="easy",
        num_questions=5
    )
    print(quiz)