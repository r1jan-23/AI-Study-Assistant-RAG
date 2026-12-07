from dotenv import load_dotenv
load_dotenv()
import os
HF_TOKEN = os.getenv("HF_TOKEN") or os.getenv("HUGGINGFACEHUB_API_TOKEN")


from Backend.Services.retrieval_service import (
    load_vectorstore,
    create_retriever,
    retrieve_documents,
    format_docs,
) 
from Backend.Services.prompts import FLASHCARD_PROMPT
from Backend.Schema.flashcard_schema import FlashcardResponse

from typing import List, Literal, Optional
import json
from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace
import re

llm = HuggingFaceEndpoint(
    repo_id="deepseek-ai/DeepSeek-V3",
    task="text-generation"
)
model = ChatHuggingFace(llm = llm)

vectorstore = load_vectorstore()

retriever = create_retriever(
    vectorstore
)
def extract_json(
    text
):

    match = re.search(
        r"\{[\s\S]*\}",
        text
    )

    if not match:

        raise ValueError(
            "No JSON found"
        )

    return json.loads(
        match.group()
    )

def generate_flashcards(
    topic=None,
    num_flashcards=10
):
    query = (
        topic
        if topic
        else
        "important concepts definitions formulas key topics"
    )
    docs = retrieve_documents(
        query,
        retriever
    )

    context = format_docs(
        docs
    )

    prompt = FLASHCARD_PROMPT.format(
        context=context,
        num_flashcards=num_flashcards
    )

    response = model.invoke(
        prompt
    )
    content = response.content
    flashcard_dict = extract_json(
        content
    )

    return FlashcardResponse(
        **flashcard_dict
    )

if __name__ == "__main__":

    try:

        result = generate_flashcards(
            topic="Normalization",
            num_flashcards=5
        )

        print("\nSUCCESS\n")

        print(
            result.model_dump_json(
                indent=4
            )
        )

    except Exception as e:

        import traceback

        print("\nERROR\n")

        traceback.print_exc()
