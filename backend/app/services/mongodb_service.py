import os
from datetime import datetime, timezone
from typing import Any

from dotenv import load_dotenv
from pymongo import MongoClient, ReturnDocument


load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")
DATABASE_NAME = os.getenv("MONGODB_DATABASE", "saas_support")

if not MONGODB_URI:
    raise RuntimeError("MONGODB_URI is missing from the .env file")

client = MongoClient(
    MONGODB_URI,
    serverSelectionTimeoutMS=5000
)

database = client[DATABASE_NAME]

conversations_collection = database["conversations"]
tickets_collection = database["tickets"]
feedback_collection = database["feedback"]


def test_connection() -> bool:
    client.admin.command("ping")
    return True


def get_conversation_history(
    conversation_id: str,
    limit: int = 6
) -> list[dict[str, str]]:
    conversation = conversations_collection.find_one(
        {"conversation_id": conversation_id},
        {"_id": 0, "messages": 1}
    )

    if not conversation:
        return []

    messages = conversation.get("messages", [])

    return messages[-limit:]


def save_message(
    conversation_id: str,
    role: str,
    content: str
) -> None:
    message = {
        "role": role,
        "content": content,
        "created_at": datetime.now(timezone.utc)
    }

    conversations_collection.update_one(
        {"conversation_id": conversation_id},
        {
            "$setOnInsert": {
                "conversation_id": conversation_id,
                "created_at": datetime.now(timezone.utc)
            },
            "$set": {
                "updated_at": datetime.now(timezone.utc)
            },
            "$push": {
                "messages": message
            }
        },
        upsert=True
    )


def clear_conversation(conversation_id: str) -> bool:
    result = conversations_collection.delete_one(
        {"conversation_id": conversation_id}
    )

    return result.deleted_count > 0


def create_ticket(
    conversation_id: str,
    message: str,
    ticket_id: str
) -> dict[str, Any]:
    ticket = {
        "ticket_id": ticket_id,
        "conversation_id": conversation_id,
        "message": message,
        "status": "open",
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc)
    }

    tickets_collection.insert_one(ticket)

    ticket.pop("_id", None)

    return ticket


def get_ticket(ticket_id: str) -> dict[str, Any] | None:
    return tickets_collection.find_one(
        {"ticket_id": ticket_id},
        {"_id": 0}
    )


def update_ticket_status(
    ticket_id: str,
    status: str
) -> dict[str, Any] | None:
    return tickets_collection.find_one_and_update(
        {"ticket_id": ticket_id},
        {
            "$set": {
                "status": status,
                "updated_at": datetime.now(timezone.utc)
            }
        },
        return_document=ReturnDocument.AFTER,
        projection={"_id": 0}
    )