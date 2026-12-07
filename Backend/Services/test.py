from dotenv import load_dotenv
load_dotenv(override=True)

from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace

llm = HuggingFaceEndpoint(
    repo_id="Qwen/Qwen2.5-14B-Instruct",
    task="text-generation"
)
model = ChatHuggingFace(llm = llm)
print(model.invoke("Hello"))