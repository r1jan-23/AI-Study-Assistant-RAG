from fastapi import FastAPI

from fastapi.middleware.cors import (
    CORSMiddleware
)

from Backend.API.upload_routes import (
    router as upload_router
)

from Backend.API.chat_routes import (
    router as chat_router
)

from Backend.API.quiz_routes import (
    router as quiz_router
)
from Backend.API.analysis_routes import (
    router as analysis_router
)
from Backend.API.flashcard_routes import (
    router as flashcard_router
)

app = FastAPI(
    title="Study Assistant API",
    description="RAG-based AI Study Assistant",
    version="1.0.0"
)


# CORS

app.add_middleware(
    CORSMiddleware,

    allow_origins=["*"],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"]
)


# Routers

app.include_router(
    upload_router
)

app.include_router(
    chat_router
)

app.include_router(
    quiz_router
)
app.include_router(
    analysis_router
)
app.include_router(
    flashcard_router
)

# Health Check

@app.get("/")
def home():

    return {
        "message":
        "Study Assistant API Running"
    }


@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }