import os

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise RuntimeError(
        "OPENAI_API_KEY is missing from the .env file"
    )

openai_client = OpenAI(api_key=api_key)


def generate_reply(
    message: str,
    conversation_text: str,
    context: str
) -> str:
    instructions = f"""
You are a customer-support chatbot.

Answer using only the support information provided below.

Use the previous conversation to understand follow-up questions.

Rules:
1. Do not invent policies, timelines, prices, or conditions.
2. If the answer is not available, say:
   "I don't have enough information to answer that.
   Please contact a support agent."
3. Keep the answer polite and concise.
4. Do not mention RAG, embeddings, vector databases, or context.
5. Do not claim to check a real order or customer account.

Previous conversation:

{conversation_text}

Support information:

{context}
"""

    response = openai_client.responses.create(
        model="gpt-4.1-mini",
        instructions=instructions,
        input=message
    )

    return response.output_text