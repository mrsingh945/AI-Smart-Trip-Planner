
import json
import re

from services.search_service import search_travel_info
from services.llm_service import get_llm


# ----------------------------------
# HOTEL RECOMMENDATIONS
# ----------------------------------

def get_hotel_recommendations(
    destination,
    budget=None,
    travelers=None
):

    if not destination:
        raise ValueError("Destination is required.")

    query = (
        f"Find budget-friendly hotels in {destination}. "
        f"Include hotel names, locations, facilities, "
        f"prices, ratings and booking website URLs. "
        f"Budget: {budget or 'Not specified'}. "
        f"Travelers: {travelers or 'Not specified'}. "
        f"Do not invent prices or availability."
    )

    # Search hotel information using Tavily
    search_results = search_travel_info(query)

    # Extract search content
    results = search_results.get("results", [])

    if not results:
        return {"hotels": []}

    search_content = json.dumps(results, ensure_ascii=False)

    # Generate structured hotel recommendations
    llm = get_llm()

    prompt = f"""
You are a hotel recommendation assistant.

Extract a maximum of 5 hotels from the search results.

Destination: {destination}
Budget: {budget or "Not specified"}

Search Results:
{search_content}

Return ONLY valid JSON in this format:

{{
    "hotels": [
        {{
            "name": "Hotel name",
            "location": "Location",
            "price": "Price per night",
            "rating": "Rating",
            "facilities": ["Wi-Fi", "Restaurant"],
            "booking_url": "URL",
            "description": "One short sentence"
        }}
    ]
}}

Rules:
- Use only hotels mentioned in search results.
- Never invent prices or ratings.
- Use "Not available" for missing details.
- Use only URLs found in search results.
- Return maximum 5 hotels.
- No Markdown or additional explanation.
"""

    response = llm.invoke(prompt)

    response_text = response.content.strip()

    # Remove Markdown code fences if present
    response_text = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        response_text,
        flags=re.IGNORECASE
    )

    try:
        hotel_data = json.loads(response_text)

        if not isinstance(hotel_data.get("hotels"), list):
            raise ValueError("Invalid hotel response format.")

        return hotel_data

    except (json.JSONDecodeError, ValueError) as e:
        raise RuntimeError(
            f"Unable to format hotel recommendations: {e}"
        ) from e


# ----------------------------------
# FLIGHT RECOMMENDATIONS
# ----------------------------------

def get_flight_recommendations(
    starting_location,
    destination,
    start_date=None,
    travelers=None
):

    if not starting_location or not destination:
        raise ValueError(
            "Starting location and destination are required."
        )

    query = (
        f"Find flights ONLY from {starting_location} "
        f"to {destination}. "
        f"Do not include reverse direction flights. "
        f"Travel date: {start_date or 'Not specified'}. "
        f"Passengers: {travelers or 'Not specified'}. "
        f"Show airline, departure time, arrival time, "
        f"duration, stops and approximate fare in INR. "
        f"Prefer trusted booking websites. "
        f"Do not invent live availability or prices."
    )

    # Search using Tavily
    search_results = search_travel_info(query)

    results = search_results.get("results", [])

    if not results:
        return {"flights": []}

    # Keep search information compact to save tokens
    search_content = []

    for item in results[:5]:
        search_content.append({
            "title": item.get("title", ""),
            "content": item.get("content", "")[:1500],
            "url": item.get("url", "")
        })

    llm = get_llm()

    prompt = f"""
You are a flight recommendation assistant.

Extract a maximum of 5 flight options from these search results.

Route: {starting_location} to {destination}
Travel date: {start_date or "Not specified"}
Travelers: {travelers or "Not specified"}

SEARCH RESULTS:
{json.dumps(search_content, ensure_ascii=False)}

Return ONLY valid JSON:

{{
    "flights": [
        {{
            "airline": "Airline name",
            "departure": "Departure time",
            "arrival": "Arrival time",
            "duration": "Flight duration",
            "stops": "Non-stop or 1 stop",
            "price": "Approximate fare in INR",
            "booking_url": "Website URL",
            "description": "One short sentence"
        }}
    ]
}}

Rules:
- Only include flights from the requested origin to destination.
- Never include reverse direction flights.
- Never invent flight details or prices.
- Use "Not available" for missing information.
- Use only URLs present in the search results.
- Return maximum 5 flights.
- No Markdown or explanations outside JSON.
"""

    response = llm.invoke(prompt)
    response_text = response.content.strip()

    # Remove Markdown code fences
    response_text = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        response_text,
        flags=re.IGNORECASE
    ).strip()

    # Extract JSON object
    start = response_text.find("{")
    end = response_text.rfind("}")

    if start == -1 or end == -1:
        raise RuntimeError(
            "Groq did not return valid flight JSON."
        )

    response_text = response_text[start:end + 1]

    try:
        flight_data = json.loads(response_text)

        if not isinstance(flight_data.get("flights"), list):
            raise ValueError("Invalid flight response format.")

        return flight_data

    except (json.JSONDecodeError, ValueError) as e:
        raise RuntimeError(
            f"Unable to format flight recommendations: {e}"
        ) from e
