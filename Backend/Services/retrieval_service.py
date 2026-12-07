from dotenv import load_dotenv
load_dotenv(override=True)
import os
HF_TOKEN = os.getenv("HF_TOKEN") or os.getenv("HUGGINGFACEHUB_API_TOKEN")
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_classic.retrievers import MultiQueryRetriever
from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace, HuggingFaceEndpointEmbeddings
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser


def load_vectorstore():

    embeddings = HuggingFaceEmbeddings(
        model="BAAI/bge-base-en-v1.5",
    )

    vectorstore = Chroma(
        persist_directory="Backend/Data/chroma_db",
        embedding_function=embeddings
    )

    return vectorstore

def create_retriever(vectorstore):

    base_retriever = vectorstore.as_retriever(
        search_type="mmr",
        search_kwargs={"k": 5}
    )
    load_dotenv(override=True)
    llm = HuggingFaceEndpoint(
        repo_id="Qwen/Qwen2.5-14B-Instruct",
        task="text-generation"
    )
    model = ChatHuggingFace(llm = llm)
    retriever = MultiQueryRetriever.from_llm(
        retriever=base_retriever,
        llm=model
    )

    return retriever

def format_docs(docs):

    return "\n\n".join(
        doc.page_content
        for doc in docs
    )

def retrieve_documents(query, retriever):

    docs = retriever.invoke(query)

    return docs




