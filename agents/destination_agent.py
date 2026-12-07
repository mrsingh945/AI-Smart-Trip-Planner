
from services.llm_service import get_llm
from services.search_service import search_travel_info

from prompts.trip_prompts import (
    DESTINATION_RECOMMENDATION_PROMPT
)


def recommend_destinations(trip_details):
    """
    Recommend travel destinations using
    Groq LLM and Tavily web search.
    """

    # Extract user preferences

    starting_location = trip_details["starting_location"]
    budget = trip_details["budget"]
    travelers = trip_details["travelers"]
    travel_style = trip_details["travel_style"]
    interests = trip_details["interests"]

    start_date = trip_details["start_date"]
    end_date = trip_details["end_date"]

    # Create search query

    search_query = (
        f"Best travel destinations in India for "
        f"travelers starting from {starting_location}. "
        f"Total budget INR {budget} for {travelers} people. "
        f"Travel interests: {', '.join(interests)}. "
        f"Travel style: {travel_style}. "
        f"Include attractions and approximate travel costs."
    )

    # Search real-world information using Tavily

    search_results = search_travel_info(search_query)

    # Extract search information

    if isinstance(search_results, dict):

        results = search_results.get("results", [])

        search_context = "\n\n".join(
            [
                f"Title: {item.get('title', '')}\n"
                f"Content: {item.get('content', '')}\n"
                f"URL: {item.get('url', '')}"
                for item in results
            ]
        )

        if search_results.get("answer"):
            search_context += (
                "\n\nSearch Summary:\n"
                + str(search_results["answer"])
            )

    else:

        search_context = str(search_results)

    # Prepare trip details

    formatted_details = f"""
    Starting Location: {starting_location}
    Budget: INR {budget}
    Travelers: {travelers}
    Travel Style: {travel_style}
    Interests: {', '.join(interests)}
    Departure Date: {start_date}
    Return Date: {end_date}
    """

    # Prepare prompt

    prompt = DESTINATION_RECOMMENDATION_PROMPT.format(
        trip_details=formatted_details,
        search_context=search_context
    )

    # Initialize Groq LLM

    llm = get_llm()

    # Generate recommendations

    response = llm.invoke(prompt)

    return response.content
