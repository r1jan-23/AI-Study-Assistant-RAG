# AI Study Assistant

An end-to-end AI-powered learning platform that transforms static study material into an interactive learning experience using Retrieval-Augmented Generation (RAG), Large Language Models (LLMs), and vector search.

## Overview

AI Study Assistant enables students to upload academic PDFs and interact with the content through conversational AI, automatically generated quizzes, personalized performance analysis, revision plans, and flashcards.

The project combines FastAPI, LangChain, ChromaDB, Hugging Face LLMs, and Streamlit to deliver a complete full-stack GenAI application.

---

## Features

### PDF Knowledge Base

* Upload academic PDFs
* Automatic document ingestion and processing
* Semantic vector storage using ChromaDB

### Conversational Study Chat

* Retrieval-Augmented Generation (RAG)
* Context-aware question answering
* Multiple learning modes:

  * Normal
  * Beginner
  * Interview
  * Exam Revision

### AI Quiz Generation

* Dynamic MCQ generation from uploaded material
* Adjustable difficulty levels
* Topic-focused quiz creation

### Quiz Evaluation

* Automatic answer assessment
* Score calculation
* Topic-wise performance tracking

### AI Performance Analysis

* Personalized learning feedback
* Weak-topic identification
* Revision recommendations
* Structured study plans

### Flashcard Generation

* AI-generated revision flashcards
* Topic-specific learning cards
* Rapid review workflow

---

## Tech Stack

### Backend

* FastAPI
* Pydantic
* LangChain

### AI & NLP

* Hugging Face LLMs
* Retrieval-Augmented Generation (RAG)
* Prompt Engineering

### Vector Database

* ChromaDB
* BAAI/bge-base-en-v1.5 Embeddings

### Frontend

* Streamlit

### Supporting Libraries

* Python
* Requests
* Matplotlib
* Pandas

---

## System Architecture

PDF Upload
→ Text Extraction
→ Chunking
→ Embedding Generation
→ ChromaDB Vector Store

User Query
→ Semantic Retrieval
→ Relevant Context Extraction
→ LLM Processing
→ Response Generation

Additional AI Pipelines:

* Quiz Generation
* Quiz Evaluation
* Performance Analytics
* Flashcard Creation

---

## Project Structure

```text
STUDYASSISTANT
│
├── Backend
│   ├── API
│   ├── Schema
│   ├── Services
│   ├── Data
│   ├── Uploads
│   └── main.py
│
├── Frontend
│   ├── app.py
│   ├── api.py
│   └── components.py
│
├── .env
├── requirements.txt
└── README.md
```

---

## Key Engineering Concepts Demonstrated

* Retrieval-Augmented Generation (RAG)
* Vector Databases
* Semantic Search
* FastAPI REST APIs
* Service-Oriented Backend Design
* Prompt Engineering
* Pydantic Validation
* Full-Stack AI Application Development
* LLM Integration
* Document Intelligence Systems

---

## Running the Project

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Start Backend

```bash
uvicorn Backend.main:app --reload
```

Backend:

```text
http://localhost:8000
```

Swagger Docs:

```text
http://localhost:8000/docs
```

### Start Frontend

```bash
streamlit run Frontend/app.py
```

---

## Future Improvements

* Conversational Memory
* Hybrid Search
* Multi-Agent Learning Workflows
* Spaced Repetition System
* User Authentication
* Learning Progress Tracking
* Cloud Deployment

---

## Author

Rijan Poudel

Built as a practical exploration of Generative AI, Retrieval-Augmented Generation, FastAPI backend engineering, and intelligent educational systems.
