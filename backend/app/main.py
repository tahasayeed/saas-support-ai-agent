from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.chat import router as chat_router
from app.services.rag_service import get_document_count

app = FastAPI(
    title="Customer Support Chatbot",
    version="1.0.0"
)

# Allow React frontend to communicate with FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)


@app.get("/")
def home() -> dict[str, str]:
    return {
        "message": "Customer Support Chatbot is working"
    }


@app.get("/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "documents_in_database": get_document_count()
    }