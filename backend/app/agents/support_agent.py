from typing import Any, Literal, TypedDict
from uuid import uuid4

from langgraph.graph import END, START, StateGraph

from app.services.mongodb_service import (
    create_ticket,
    get_conversation_history,
    save_message,
)
from app.services.openai_service import generate_reply
from app.services.rag_service import retrieve_documents


class SupportAgentState(TypedDict, total=False):
    conversation_id: str
    message: str

    intent: str
    conversation_text: str

    retrieved_documents: list[dict[str, Any]]
    context: str

    reply: str
    sources: list[str]

    escalated: bool
    ticket_id: str | None


def load_history_node(
    state: SupportAgentState
) -> SupportAgentState:
    history = get_conversation_history(
        state["conversation_id"],
        limit=6
    )

    conversation_lines = []

    for item in history:
        conversation_lines.append(
            f"{item['role']}: {item['content']}"
        )

    return {
        "conversation_text": "\n".join(
            conversation_lines
        )
    }


def classify_intent_node(
    state: SupportAgentState
) -> SupportAgentState:
    message = state["message"].lower()

    escalation_phrases = [
        "human agent",
        "real person",
        "customer care",
        "support agent",
        "speak to someone",
        "talk to someone",
        "manager",
        "representative"
    ]

    ticket_phrases = [
        "create a ticket",
        "raise a ticket",
        "open a ticket",
        "file a complaint",
        "register a complaint",
        "support ticket"
    ]

    if any(
        phrase in message
        for phrase in escalation_phrases
    ):
        intent = "human_escalation"

    elif any(
        phrase in message
        for phrase in ticket_phrases
    ):
        intent = "create_ticket"

    else:
        intent = "knowledge_base"

    return {
        "intent": intent,
        "escalated": False,
        "ticket_id": None
    }


def route_by_intent(
    state: SupportAgentState
) -> Literal[
    "retrieve_documents",
    "human_escalation",
    "create_ticket"
]:
    intent = state.get(
        "intent",
        "knowledge_base"
    )

    if intent == "human_escalation":
        return "human_escalation"

    if intent == "create_ticket":
        return "create_ticket"

    return "retrieve_documents"


def retrieve_documents_node(
    state: SupportAgentState
) -> SupportAgentState:
    documents = retrieve_documents(
        question=state["message"]
    )

    return {
        "retrieved_documents": documents
    }


def build_context_node(
    state: SupportAgentState
) -> SupportAgentState:
    documents = state.get(
        "retrieved_documents",
        []
    )

    context_parts = []

    for document in documents:
        context_parts.append(
            f"Source: {document['source']}\n"
            f"{document['content']}"
        )

    return {
        "context": "\n\n---\n\n".join(
            context_parts
        ),
        "sources": [
            document["source"]
            for document in documents
        ]
    }


def generate_reply_node(
    state: SupportAgentState
) -> SupportAgentState:
    documents = state.get(
        "retrieved_documents",
        []
    )

    if not documents:
        return {
            "reply": (
                "I don't have enough information to answer that. "
                "Please contact a support agent."
            ),
            "sources": []
        }

    reply = generate_reply(
        message=state["message"],
        conversation_text=state.get(
            "conversation_text",
            ""
        ),
        context=state.get(
            "context",
            ""
        )
    )

    return {
        "reply": reply,
        "escalated": False
    }


def human_escalation_node(
    state: SupportAgentState
) -> SupportAgentState:
    return {
        "reply": (
            "I understand. I am escalating your request "
            "to a human support agent."
        ),
        "sources": [],
        "escalated": True,
        "ticket_id": None
    }


def create_ticket_node(
    state: SupportAgentState
) -> SupportAgentState:
    ticket_id = f"TKT-{uuid4().hex[:8].upper()}"

    create_ticket(
        conversation_id=state["conversation_id"],
        message=state["message"],
        ticket_id=ticket_id
    )

    return {
        "reply": (
            "Your support ticket has been created successfully. "
            f"Your ticket ID is {ticket_id}."
        ),
        "sources": [],
        "ticket_id": ticket_id,
        "escalated": True
    }


def save_conversation_node(
    state: SupportAgentState
) -> SupportAgentState:
    save_message(
        conversation_id=state["conversation_id"],
        role="user",
        content=state["message"]
    )

    save_message(
        conversation_id=state["conversation_id"],
        role="assistant",
        content=state["reply"]
    )

    return {}


def build_support_agent():
    graph_builder = StateGraph(
        SupportAgentState
    )

    graph_builder.add_node(
        "load_history",
        load_history_node
    )

    graph_builder.add_node(
        "classify_intent",
        classify_intent_node
    )

    graph_builder.add_node(
        "retrieve_documents",
        retrieve_documents_node
    )

    graph_builder.add_node(
        "build_context",
        build_context_node
    )

    graph_builder.add_node(
        "generate_reply",
        generate_reply_node
    )

    graph_builder.add_node(
        "human_escalation",
        human_escalation_node
    )

    graph_builder.add_node(
        "create_ticket",
        create_ticket_node
    )

    graph_builder.add_node(
        "save_conversation",
        save_conversation_node
    )

    graph_builder.add_edge(
        START,
        "load_history"
    )

    graph_builder.add_edge(
        "load_history",
        "classify_intent"
    )

    graph_builder.add_conditional_edges(
        "classify_intent",
        route_by_intent,
        {
            "retrieve_documents": "retrieve_documents",
            "human_escalation": "human_escalation",
            "create_ticket": "create_ticket"
        }
    )

    graph_builder.add_edge(
        "retrieve_documents",
        "build_context"
    )

    graph_builder.add_edge(
        "build_context",
        "generate_reply"
    )

    graph_builder.add_edge(
        "generate_reply",
        "save_conversation"
    )

    graph_builder.add_edge(
        "human_escalation",
        "save_conversation"
    )

    graph_builder.add_edge(
        "create_ticket",
        "save_conversation"
    )

    graph_builder.add_edge(
        "save_conversation",
        END
    )

    return graph_builder.compile()


support_agent = build_support_agent()