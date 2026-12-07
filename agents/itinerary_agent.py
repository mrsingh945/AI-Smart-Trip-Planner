from datetime import date

from services.llm_service import get_llm
from services.search_service import search_travel_info
from prompts.trip_prompts import ITINERARY_GENERATION_PROMPT


# ----------------------------------
# GENERATE AI TRAVEL ITINERARY
# ----------------------------------

def generate_itinerary(trip_details, destination, research_context=None):

    try:
        # Extract travel details
        starting_location = trip_details["starting_location"]
        start_date = trip_details["start_date"]
        end_date = trip_details["end_date"]
        travelers = trip_details["travelers"]
        budget = trip_details["budget"]
        travel_style = trip_details["travel_style"]
        interests = trip_details["interests"]
        special_requests = trip_details["special_requests"]

        # Calculate trip duration
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)

        total_days = (end - start).days + 1

        if total_days <= 0:
            raise ValueError("Return date must be after departure date.")

        # Get research information if not already available
        if not research_context:

            query = (
                f"Best tourist attractions, sightseeing places, "
                f"local food and travel tips in {destination}"
            )

            search_results = search_travel_info(query)

            if isinstance(search_results, dict):
                research_context = str(
                    search_results.get("results", [])
                )

                if search_results.get("answer"):
                    research_context += (
                        "\nSearch Summary:\n"
                        + str(search_results["answer"])
                    )
            else:
                research_context = str(search_results)

        # Prepare user details
        formatted_details = f"""
        Starting Location: {starting_location}
        Destination: {destination}
        Departure Date: {start_date}
        Return Date: {end_date}
        Total Trip Duration: {total_days} days
        Number of Travelers: {travelers}
        Total Budget: INR {budget}
        Travel Style: {travel_style}
        Interests: {', '.join(interests)}
        Special Requests: {special_requests}
        """

        # Prepare prompt
        prompt = ITINERARY_GENERATION_PROMPT.format(
            trip_details=formatted_details,
            research_context=research_context
        )

        # Generate itinerary using Groq
        llm = get_llm()

        response = llm.invoke(prompt)

        return response.content

    except Exception as e:
        raise RuntimeError(
            f"Itinerary generation failed: {str(e)}"
        ) from e