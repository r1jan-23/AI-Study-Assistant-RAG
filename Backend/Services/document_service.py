# document ko load split aur store
from dotenv import load_dotenv

load_dotenv()
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings, HuggingFaceEndpointEmbeddings
from langchain_chroma import Chroma


def load_pdf(pdf_path):

    loader = PyPDFLoader(pdf_path)

    documents = loader.load()

    return documents

def split_documents(documents):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100
    )

    chunks = splitter.split_documents(documents)

    return chunks

def create_embeddings():

    embeddings = HuggingFaceEmbeddings(
        model="BAAI/bge-base-en-v1.5",
    )
    return embeddings

def store_in_chroma(chunks, embeddings):

    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory="Backend/Data/chroma_db"
    )
    return vectorstore

def ingest_pdf(pdf_path):
    print("Loading PDF...")
    documents = load_pdf(pdf_path)
    print(f"Pages Loaded: {len(documents)}")
    print("Splitting Documents...")
    chunks = split_documents(documents)
    print(f"Chunks Created: {len(chunks)}")
    print("Creating Embeddings...")
    embeddings = create_embeddings()
    print("Storing in Chroma...")
    vectorstore = store_in_chroma(
        chunks,
        embeddings
    )
    print("ingestion complete")
    return vectorstore

if __name__ == "__main__":
    ingest_pdf(
        "paper1.pdf"
    )