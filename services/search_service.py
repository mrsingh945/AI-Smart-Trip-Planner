
import os

import streamlit as st
from dotenv import load_dotenv
from langchain_tavily import TavilySearch

# Load environment variables
load_dotenv()


@st.cache_resource
def get_search_tool():
    """
    Initialize and return Tavily Search tool.
    """

    tavily_api_key = os.getenv("TAVILY_API_KEY")

    if not tavily_api_key:
        raise ValueError(
            "TAVILY_API_KEY not found. "
            "Please check your .env file."
        )

    search_tool = TavilySearch(
        max_results=5,
        topic="general"
    )

    return search_tool


def search_travel_info(query):
    """
    Search the web for travel-related information.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    try:
        search_tool = get_search_tool()

        response = search_tool.invoke({
            "query": query
        })

        return response

    except Exception as e:
        raise RuntimeError(
            f"Tavily search failed: {str(e)}"
        ) from e
