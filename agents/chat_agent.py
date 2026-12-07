
from services.llm_service import get_llm


def get_chat_response(
    user_message,
    chat_history,
    trip_context
):
    """
    Generate a conversational response using Groq.
    """

    llm = get_llm()

    # Prepare recent conversation history
    history_text = ""

    for message in chat_history[-10:]:

        role = message["role"].capitalize()
        content = message["content"]

        history_text += f"\n{role}: {content}\n"

    # Prepare chatbot prompt
    prompt = f"""
You are an intelligent AI Travel Assistant.

Your job is to help users with travel-related questions.

Instructions:
1. Use the provided trip information when answering.
2. Give clear, practical and friendly answers.
3. Remember the context of the ongoing conversation.
4. Provide suggestions related to destinations,
   sightseeing, food, transportation, packing and budgets.
5. If information is unavailable, clearly say so.
6. Do not invent live weather, hotel prices or flight prices.
7. Keep answers easy to understand.

TRIP INFORMATION:
{trip_context}

PREVIOUS CONVERSATION:
{history_text}

USER QUESTION:
{user_message}

Provide a helpful response:
"""

    response = llm.invoke(prompt)

    return response.content
