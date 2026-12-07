
import os
import streamlit as st

from dotenv import load_dotenv
from langchain_groq import ChatGroq

# Load environment variables
load_dotenv()


def get_llm():

    """
    Initialize and return the Groq LLM.
    """

    groq_api_key = os.getenv("GROQ_API_KEY")

    if not groq_api_key:
        raise ValueError(
            "GROQ_API_KEY not found. "
            "Please check your .env file."
        )

    llm = ChatGroq(
        model="openai/gpt-oss-120b",
        temperature=0,
        api_key=groq_api_key
    )

    return llm


def test_llm_connection():

    """
    Test the Groq LLM connection.
    """

    try:

        llm = get_llm()

        response = llm.invoke(
            "Introduce yourself as an AI Smart Trip Planner "
            "in 2 short sentences."
        )

        return response.content

    except Exception as e:

        raise RuntimeError(
            f"Groq connection failed: {str(e)}"
        ) from e
