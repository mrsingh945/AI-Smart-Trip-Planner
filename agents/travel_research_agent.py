
from langchain.agents import create_agent
from langchain_core.tools import tool

from services.llm_service import get_llm
from services.search_service import search_travel_info
from prompts.trip_prompts import TRAVEL_RESEARCH_PROMPT


# ----------------------------------
# LIMIT TAVILY SEARCH RESULTS
# ----------------------------------

def get_compact_results(search_results):

    if isinstance(search_results, dict):
        results = search_results.get("results", [])
    elif isinstance(search_results, list):
        results = search_results
    else:
        return str(search_results)[:500]

    if not results:
        return "No search results found."

    compact_results = []

    # Only process the first 2 results
    for index, item in enumerate(results[:2], start=1):

        if not isinstance(item, dict):
            continue

        title = str(item.get("title", "Unknown"))[:100]
        content = str(item.get("content", ""))[:350]
        url = str(item.get("url", ""))[:150]

        compact_results.append(
            f"""
            Result {index}
            Title: {title}
            Information: {content}
            Source: {url}
            """
        )

    return "\n".join(compact_results) or "No useful search results found."


# ----------------------------------
# TRAVEL RESEARCH TOOLS
# ----------------------------------

@tool
def search_attractions(destination: str):
    """Search for popular tourist attractions and sightseeing places."""

    query = f"Best tourist attractions in {destination}"

    results = search_travel_info(query)

    return get_compact_results(results)


@tool
def search_hotels(destination: str):
    """Search for hotels and accommodation options."""

    query = f"Popular hotels in {destination}"

    results = search_travel_info(query)

    return get_compact_results(results)


@tool
def search_restaurants(destination: str):
    """Search for famous restaurants and local food."""

    query = f"Famous restaurants and local food in {destination}"

    results = search_travel_info(query)

    return get_compact_results(results)


@tool
def search_transport(destination: str):
    """Search for local transportation and connectivity information."""

    query = f"Local transportation and connectivity in {destination}"

    results = search_travel_info(query)

    return get_compact_results(results)


# ----------------------------------
# CREATE TRAVEL RESEARCH AGENT
# ----------------------------------

def create_travel_research_agent():

    llm = get_llm()

    tools = [
        search_attractions,
        search_hotels,
        search_restaurants,
        search_transport
    ]

    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt=(
            "You are an expert travel research assistant. "
            "Research attractions, hotels, restaurants and transport. "
            "Use the available tools when needed. "
            "Provide concise and useful information. "
            "Never invent facts, prices or hotel availability. "
            "Clearly mention when information is unavailable."
        )
    )

    return agent


# ----------------------------------
# GENERATE TRAVEL RESEARCH REPORT
# ----------------------------------

def research_destination(trip_details, destination):

    agent = create_travel_research_agent()

    formatted_details = f"""
Starting Location: {trip_details.get('starting_location', 'Not specified')}
Destination: {destination}
Departure: {trip_details.get('start_date', 'Not specified')}
Return: {trip_details.get('end_date', 'Not specified')}
Travelers: {trip_details.get('travelers', 'Not specified')}
Budget: INR {trip_details.get('budget', 'Not specified')}
Travel Style: {trip_details.get('travel_style', 'Not specified')}
Interests: {', '.join(map(str, trip_details.get('interests', [])))}
Special Requests: {trip_details.get('special_requests', 'None')}
"""

    prompt = TRAVEL_RESEARCH_PROMPT.format(
        trip_details=formatted_details
    )

    response = agent.invoke({
        "messages": [
            {"role": "user", "content": prompt}
        ]
    })

    return response["messages"][-1].content
