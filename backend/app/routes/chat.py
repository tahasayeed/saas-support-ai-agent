from fastapi import APIRouter, HTTPException

from app.agents.support_agent import support_agent
from app.models.schemas import (
    ChatRequest,
    ChatResponse,
    Source
)


router = APIRouter()


@router.post(
    "/chat",
    response_model=ChatResponse
)
def chat(
    request: ChatRequest
) -> ChatResponse:
    try:
        result = support_agent.invoke(
            {
                "conversation_id": (
                    request.conversation_id
                ),
                "message": request.message
            }
        )

        sources = [
            Source(filename=filename)
            for filename in result.get(
                "sources",
                []
            )
        ]

        return ChatResponse(
            reply=result["reply"],
            intent=result.get(
                "intent",
                "knowledge_base"
            ),
            escalated=result.get(
                "escalated",
                False
            ),
            ticket_id=result.get(
                "ticket_id"
            ),
            sources=sources
        )

    except Exception as error:
        print("Agent error:", error)

        raise HTTPException(
            status_code=500,
            detail=(
                "Unable to generate chatbot response"
            )
        ) from error