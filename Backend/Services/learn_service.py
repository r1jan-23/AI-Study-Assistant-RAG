from dotenv import load_dotenv
load_dotenv(override=True)
import os
HF_TOKEN = os.getenv("HF_TOKEN") or os.getenv("HUGGINGFACEHUB_API_TOKEN")
from Backend.Services.retrieval_service import (
    load_vectorstore,
    create_retriever,
    retrieve_documents,
    format_docs
)
from Backend.Services.prompts import RAG_PROMPT
from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser





def get_mode_instruction(mode: str):

    mode_map = {
        "normal":
        """
        Give a balanced explanation.
        Be clear and concise.
        Use the provided context whenever possible.
        """,

        "beginner":
        """
        Explain concepts in simple language.
        Avoid jargon when possible.
        Use examples and analogies.
        Assume the student is learning the topic for the first time.
        """,

        "interview":
        """
        Focus on concepts, tradeoffs, and practical understanding.
        Highlight common interview questions and follow-up points.
        Mention important technical details.
        """,

        "exam":
        """
        Focus on revision-oriented explanations.
        Use bullet points.
        Highlight key definitions and important facts.
        Keep the answer concise and easy to revise.
        """
    }
    return mode_map.get(
        mode,
        mode_map["normal"]
    )


def contextualize_question(
    question,
    chat_history,
    llm
):
    rewrite_prompt = f"""
            Given the chat history and the latest user question,
            formulate a standalone question that can be understood
            without the chat history.

            Do NOT answer the question.
            Only rewrite it if needed.
            Chat History:
            {chat_history}

            Current Question:
            {question}

            Standalone Question:
    """

    standalone_question = llm.invoke(
        rewrite_prompt
    )

    return standalone_question.content

def create_rag_chain():
    prompt = ChatPromptTemplate.from_template(
        RAG_PROMPT
    )

    llm = HuggingFaceEndpoint(
        repo_id="deepseek-ai/DeepSeek-V3",
        task="text-generation",
        huggingfacehub_api_token=HF_TOKEN,
    )
    model = ChatHuggingFace(llm = llm)

    chain = (
        prompt
        | model
        | StrOutputParser()
    )

    return chain


vectorstore = load_vectorstore()

retriever = create_retriever(
    vectorstore
)
rag_chain = create_rag_chain()

def ask_question(
    question,
    chat_history,
    mode = "normal"
):

    
    llm = HuggingFaceEndpoint(
        repo_id="Qwen/Qwen2.5-14B-Instruct",
        task="text-generation",
        huggingfacehub_api_token=HF_TOKEN,
    )
    model = ChatHuggingFace(llm = llm)

    # Step 1
    standalone_question = contextualize_question(
        question,
        chat_history,
        model
    )

    # print(
    #     f"\nStandalone Question:\n{standalone_question}\n"
    # )

    # Step 2
    docs = retrieve_documents(
        standalone_question,
        retriever
    )

    # Debug
    # print("\nRetrieved Docs:\n")
    # print("Docs Count:", len(docs))
    sources = []
    for i, doc in enumerate(docs):

        # print(f"Chunk {i+1}")

        # print(
        #     doc.page_content[:300]
        # )

        print("-"*50)
        sources.append(
            {
                "content": doc.page_content,
                "page": doc.metadata.get("page")
            }
        )
        print("Docs Count:", len(sources))

    # Step 3
    context = format_docs(docs)

    # Step 4
    mode_instruction = get_mode_instruction(mode)
    answer = rag_chain.invoke(
        {
            "context": context,
            "question": standalone_question,
            "mode_instructions": mode_instruction
        }
    )
    chat_history.append(
        {
            "role": "human",
            "content": question
        }
    )
    
    chat_history.append(
        {
            "role": "ai",
            "content": answer
        }
    )
    
    return {
        "answer": answer,
        "sources": sources,
        "standalone_question": standalone_question
    }


if __name__ == "__main__":

    chatHistory = []

    result1 = ask_question(
        "What is self attention?",
        chatHistory,
        "normal"
    )

    print(result1["answer"])

    print("="*50)

    result2 = ask_question(
        "What are its limitations?",
        chatHistory,
        "normal"
    )

    print(result2["answer"])

