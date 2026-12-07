from services.search_service import search_travel_info
from services.llm_service import test_llm_connection
from agents.itinerary_agent import generate_itinerary
from agents.destination_agent import recommend_destinations
from agents.travel_research_agent import research_destination
from utils.budget_utils import calculate_budget
from streamlit_folium import st_folium
from utils.map_utils import create_route_map 
from utils.pdf_utils import generate_trip_pdf
import streamlit as st 
import re
from urllib.parse import urlparse
from services.image_service import get_destination_images
from agents.chat_agent import get_chat_response
from datetime import date, timedelta
from services.weather_service import (
    get_weather,
    get_weather_description
)
from services.booking_service import (
    get_hotel_recommendations,
    get_flight_recommendations
)
import folium

from services.attractions_service import get_nearby_attractions
import logging 
# ----------------------------------
# ERROR HANDLING
# ----------------------------------

logging.basicConfig(
    filename="trip_planner_errors.log",
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def handle_error(error, feature_name):
    logging.exception(f"Error in {feature_name}: {error}")
    st.error(f"Unable to complete {feature_name}.")
    st.exception(error)

import re
from urllib.parse import urlparse


def display_search_results(search_result, category="travel"):

    if not isinstance(search_result, dict):
        st.write(search_result)
        return

    results = search_result.get("results", [])
    answer = search_result.get("answer")

    if answer:
        st.info(answer)

    if not results:
        st.warning("No recommendations found.")
        return

    for index, item in enumerate(results, start=1):

        title = item.get("title", "Travel Recommendation")
        content = item.get("content", "Details unavailable.")
        url = item.get("url", "")

        # Extract URL if it is wrapped in Markdown
        match = re.search(r"\((https?://[^)]+)\)", url)
        if match:
            url = match.group(1)

        domain = urlparse(url).netloc.replace("www.", "")

        # Clean unnecessary spaces and formatting
        content = re.sub(r"\s+", " ", content).strip()
        content = re.sub(r"#{1,6}\s*", "", content)

        with st.container(border=True):

            col1, col2 = st.columns([5, 1])

            with col1:
                st.markdown(f"### {title}")
                st.caption(f"Source: {domain or 'Web search'}")

            with col2:
                st.markdown(f"**{index:02d}**")

            st.write(
                content[:350] + ("..." if len(content) > 350 else "")
            )

            if url.startswith(("https://", "http://")):
                st.markdown(f"[🌐 Visit Website]({url})")


# ----------------------------------
# PAGE CONFIGURATION
# ----------------------------------

st.set_page_config(
    page_title="AI Smart Trip Planner",
    page_icon="✈️",
    layout="wide"
) 


# ----------------------------------
# PROFESSIONAL DASHBOARD STYLING
# ----------------------------------

# st.markdown("""
# <style>

# /* Main application background */
# .stApp {
#     background: #F5F7FB;
# }

# /* Main content spacing */
# .block-container {
#     padding-top: 2rem;
#     padding-bottom: 3rem;
#     max-width: 1250px;
# }

# /* Main headings */
# h1, h2, h3 {
#     color: #17365D;
#     font-weight: 700;
# }

# /* Tab navigation */
# .stTabs [data-baseweb="tab-list"] {
#     gap: 12px;
#     border-bottom: 2px solid #E2E8F0;
# }

# .stTabs [data-baseweb="tab"] {
#     background-color: #EAF0F8;
#     border-radius: 8px 8px 0 0;
#     padding: 12px 18px;
#     color: #334155;
#     font-weight: 600;
# }

# .stTabs [aria-selected="true"] {
#     background-color: #17365D !important;
#     color: white !important;
# }

# /* Metric cards */
# [data-testid="stMetric"] {
#     background: white;
#     border: 1px solid #E2E8F0;
#     padding: 18px;
#     border-radius: 12px;
#     box-shadow: 0 3px 10px rgba(0,0,0,0.04);
# }

# /* Buttons */
# .stButton > button {
#     background-color: #17365D;
#     color: white;
#     border: none;
#     border-radius: 8px;
#     padding: 10px 20px;
#     font-weight: 600;
# }

# .stButton > button:hover {
#     background-color: #2878B5;
#     color: white;
#     border: none;
# }

# /* Download buttons */
# .stDownloadButton > button {
#     background-color: #27865C;
#     color: white;
#     border: none;
#     border-radius: 8px;
#     font-weight: 600;
#     padding: 10px 20px;
# }

# .stDownloadButton > button:hover {
#     background-color: #1F704B;
#     color: white;
#     border: none;
# }

# /* Dataframes */
# [data-testid="stDataFrame"] {
#     border-radius: 10px;
#     overflow: hidden;
# }

# /* Input fields */
# .stTextInput input,
# .stNumberInput input,
# .stDateInput input,
# .stTextArea textarea {
#     border-radius: 8px;
# }

# /* Dividers */
# hr {
#     border-color: #DCE4EF;
# }

# </style>
# """, unsafe_allow_html=True)


# ----------------------------------
# SESSION STATE
# ----------------------------------

if "trip_details" not in st.session_state:
    st.session_state.trip_details = None
if "destination_recommendations" not in st.session_state:
    st.session_state.destination_recommendations = None
if "research_results" not in st.session_state:
    st.session_state.research_results = None 
if "generated_itinerary" not in st.session_state:
    st.session_state.generated_itinerary = None
if "budget_plan" not in st.session_state:
    st.session_state.budget_plan = None 
if "route_map_result" not in st.session_state:
    st.session_state.route_map_result = None
if "weather_result" not in st.session_state:
    st.session_state.weather_result = None
if "attractions_result" not in st.session_state:
    st.session_state.attractions_result = None 
# Chatbot session state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = [] 
if "hotel_results" not in st.session_state:
    st.session_state.hotel_results = None

if "flight_results" not in st.session_state:
    st.session_state.flight_results = None 
if "destination_images" not in st.session_state:
    st.session_state.destination_images = None
# ----------------------------------
# HEADER
# ----------------------------------

st.title("✈️ AI Smart Trip Planner")

st.subheader("Your Personal AI Travel Assistant")

st.write(
    "Plan your next adventure with AI. "
    "Discover destinations and generate personalized "
    "travel itineraries according to your preferences."
)

st.divider()

# ----------------------------------
# SIDEBAR
# ----------------------------------

st.sidebar.title("🌍 AI Trip Planner")

st.sidebar.write(
    "Your intelligent travel companion."
)

st.sidebar.info(
    "Enter your travel preferences "
    "and let AI plan your journey."
)

st.sidebar.markdown("---")

st.sidebar.caption(
    "Powered by Python, LangChain, Groq and Tavily"
)

# ----------------------------------
# TRIP PLANNER FORM
# ----------------------------------

st.header("🧳 Plan Your Journey")

with st.form("trip_planner_form"):

    # Destination details

    st.subheader("📍 Destination Details")

    destination_choice = st.radio(
        "Choose your destination preference:",
        [
            "I already have a destination",
            "Suggest destinations using AI"
        ],
        horizontal=True
    )

    col1, col2 = st.columns(2)

    with col1:

        starting_location = st.text_input(
            "Starting Location",
            placeholder="Example: Pune"
        )

    with col2:

        if destination_choice == "I already have a destination":

            destination = st.text_input(
                "Your Destination",
                placeholder="Example: Manali"
            )

        else:

            destination = ""

            st.info(
                "AI will recommend destinations "
                "based on your budget and interests."
            )

    st.divider()

    # Travel dates

    st.subheader("📅 Travel Dates")

    col3, col4 = st.columns(2)

    with col3:

        start_date = st.date_input(
            "Departure Date",
            value=date.today() + timedelta(days=7),
            min_value=date.today()
        )

    with col4:

        end_date = st.date_input(
            "Return Date",
            value=date.today() + timedelta(days=10),
            min_value=date.today()
        )

    st.divider()

    # Travelers and budget

    st.subheader("💰 Budget & Travelers")

    col5, col6 = st.columns(2)

    with col5:

        travelers = st.number_input(
            "Number of Travelers",
            min_value=1,
            max_value=20,
            value=2
        )

    with col6:

        budget = st.number_input(
            "Total Trip Budget (INR)",
            min_value=1000,
            value=30000,
            step=1000
        )

    st.divider()

    # Preferences

    st.subheader("🎯 Travel Preferences")

    col7, col8 = st.columns(2)

    with col7:

        travel_style = st.selectbox(
            "Travel Style",
            [
                "Budget",
                "Balanced",
                "Luxury"
            ]
        )

    with col8:

        interests = st.multiselect(
            "What interests you?",
            [
                "Adventure",
                "Nature",
                "Beaches",
                "Historical Places",
                "Food",
                "Shopping",
                "Culture",
                "Nightlife",
                "Wildlife",
                "Photography"
            ],
            default=["Nature", "Adventure"]
        )

    # Additional information

    special_requests = st.text_area(
        "Additional Requirements (Optional)",
        placeholder=(
            "Example: Prefer mountain views, "
            "vegetarian food and peaceful places."
        )
    )

    st.divider()

    submit = st.form_submit_button(
        "🚀 Generate My Trip Plan",
        use_container_width=True
    )

# ----------------------------------
# VALIDATION AND DATA COLLECTION
# ----------------------------------

if submit:

    if not starting_location.strip():

        st.error("Please enter your starting location.")

    elif (
        destination_choice == "I already have a destination"
        and not destination.strip()
    ):

        st.error("Please enter your destination.")

    elif end_date <= start_date:

        st.error("Return date must be after departure date.")

    elif not interests:

        st.error("Please select at least one interest.")

    else:

        st.session_state.trip_details = {

            "destination_choice": destination_choice,

            "starting_location": starting_location,

            "destination": destination,

            "start_date": str(start_date),

            "end_date": str(end_date),

            "travelers": travelers,

            "budget": budget,

            "travel_style": travel_style,

            "interests": interests,

            "special_requests": special_requests
        }
        st.session_state.destination_recommendations = None
        st.session_state.research_results = None
        st.session_state.generated_itinerary = None
        st.session_state.budget_plan = None 
        st.session_state.route_map_result = None
        st.success("Your travel preferences have been saved!")

# ----------------------------------
# DISPLAY TRIP DETAILS
# ----------------------------------

if st.session_state.trip_details:

    st.divider()

    st.header("📋 Your Travel Requirements")

    details = st.session_state.trip_details

    col1, col2 = st.columns(2)

    with col1:

        st.write("**Starting Location:**")
        st.write(details["starting_location"])

        st.write("**Destination Preference:**")
        st.write(details["destination_choice"])

        if details["destination"]:
            st.write("**Destination:**")
            st.write(details["destination"])

        st.write("**Travel Dates:**")
        st.write(
            f'{details["start_date"]} to {details["end_date"]}'
        )

    with col2:

        st.write("**Travelers:**")
        st.write(details["travelers"])

        st.write("**Total Budget:**")
        st.write(f'₹{details["budget"]:,}')

        st.write("**Travel Style:**")
        st.write(details["travel_style"])

        st.write("**Interests:**")
        st.write(", ".join(details["interests"]))

    st.write("**Additional Requirements:**")
    st.write(details["special_requests"] or "None")

    st.info(
        "Your travel preferences are ready. "
        "Next, we'll connect them to the AI travel agent."
    )

# ----------------------------------
# FOOTER
# ----------------------------------

st.divider()

st.caption(
    "AI Smart Trip Planner | Built using Python, "
    "Streamlit, LangChain and Groq"
)

# ----------------------------------
# GROQ LLM CONNECTION TEST
# ----------------------------------

st.divider()

st.header("🤖 AI Model Connection")

if st.button("Test Groq Connection"):

    with st.spinner("Connecting to Groq..."):

        try:

            response = test_llm_connection()

            st.success("Groq connection successful!")

            st.write(response)

        except Exception as e:

            st.error(str(e))

# ----------------------------------
# TAVILY SEARCH TEST
# ----------------------------------

st.divider()

st.header("🔎 Travel Web Search")

st.write(
    "Test whether your application can retrieve "
    "real-world travel information using Tavily."
)

search_query = st.text_input(
    "Enter your travel search query",
    placeholder="Example: Best tourist places in Manali"
)

if st.button("Search Travel Information"):

    if not search_query.strip():

        st.warning("Please enter a search query.")

    else:

        with st.spinner("Searching the web..."):

            try:

                results = search_travel_info(search_query)

                st.success("Tavily search successful!")

                # Display search results
                if isinstance(results, dict):

                    search_results = results.get(
                        "results", []
                    )

                    answer = results.get("answer")

                    if answer:
                        st.subheader("AI Search Summary")
                        st.write(answer)

                    st.subheader("Search Results")

                    for index, result in enumerate(
                        search_results, start=1
                    ):

                        with st.expander(
                            f"Result {index}: {result.get('title', 'Travel Information')}"
                        ):

                            st.write(
                                result.get("content", "")
                            )

                            if result.get("url"):
                                st.markdown(
                                    f"[Read More]({result['url']})"
                                )

                else:

                    st.write(results)

            except Exception as e:

                st.error(f"Search failed: {str(e)}")


# ----------------------------------
# AI DESTINATION RECOMMENDER
# ----------------------------------

st.divider()

st.header("🌍 AI Destination Recommendations")

details = st.session_state.trip_details

if details:

    if details["destination_choice"] == "Suggest destinations using AI":

        st.write(
            "Let AI discover the best destinations "
            "according to your travel preferences."
        )

        
if st.button(
    "✨ Find My Best Destinations",
    use_container_width=True
):

    try:

        with st.spinner(
            "AI is searching and analyzing destinations..."
        ):

            recommendations = recommend_destinations(details)

            if not recommendations:
                raise ValueError(
                    "AI returned no destination recommendations."
                )

            st.session_state.destination_recommendations = (
                recommendations
            )

        st.success(
            "Your AI destination recommendations are ready!"
        )

    except Exception as e:

        handle_error(e, "Destination Recommendations")


# Display recommendations

if st.session_state.destination_recommendations:

    st.markdown(
        st.session_state.destination_recommendations
    )

else:

    st.info(
        "Click the button to generate AI destination recommendations."
    )


# ----------------------------------
# AI TRAVEL RESEARCH AGENT
# ----------------------------------

st.divider()

st.header("🔍 AI Travel Research")

details = st.session_state.trip_details

if details:

    st.write(
        "Research attractions, hotels, restaurants and "
        "transportation for your selected destination."
    )

    # For manually selected destinations, prefill the destination.
    # For AI recommendations, enter the destination you want to explore.
    destination_to_research = st.text_input(
        "Enter destination to research",
        value=details.get("destination", ""),
        placeholder="Example: Manali, Goa, Jaipur",
        key="research_destination"
    )

    

if st.button(
    "🔎 Research My Destination",
    use_container_width=True
):

    if not destination_to_research.strip():

        st.warning("Please enter a destination first.")

    else:

        try:

            with st.spinner(
                "AI agent is researching your destination..."
            ):

                result = research_destination(
                    details,
                    destination_to_research.strip()
                )

                if not result:
                    raise ValueError(
                        "No research results were returned."
                    )

                st.session_state.research_results = result

            st.success("Destination research completed!")

        except Exception as e:

            handle_error(e, "Destination Research")


    if st.session_state.research_results:
    
        st.markdown(
            st.session_state.research_results
        )
    
    else:
    
        st.info(
            "Run AI travel research to see destination information."
        )

else:

    st.info(
        "Please submit your travel preferences first."
    )

 
# ----------------------------------
# AI ITINERARY GENERATOR
# ----------------------------------

st.divider()

st.header("🗓️ AI Travel Itinerary Generator")

details = st.session_state.trip_details

if details:

    st.write(
        "Generate a personalized day-wise travel plan "
        "based on your travel preferences."
    )

    destination_for_itinerary = st.text_input(
        "Enter destination for your itinerary",
        value=details.get("destination", ""),
        placeholder="Example: Manali, Goa, Jaipur",
        key="itinerary_destination"
    )

    
if st.button(
    "✨ Generate My Travel Itinerary",
    use_container_width=True
):
    # destination_for_itinerary = st.session_state.trip_details.get("destination", "")
    if not destination_for_itinerary.strip():

        st.warning("Please enter a destination.")

    else:

        try:

            with st.spinner(
                "AI is creating your personalized itinerary..."
            ):

                itinerary = generate_itinerary(
                    trip_details=details,
                    destination=destination_for_itinerary.strip(),
                    research_context=st.session_state.research_results
                )

                if not itinerary:
                    raise ValueError(
                        "AI returned an empty itinerary."
                    )

                st.session_state.generated_itinerary = itinerary

            st.success("Your travel itinerary was generated successfully!")

        except Exception as e:

            handle_error(e, "Itinerary Generation")

    # Display generated itinerary
    if st.session_state.generated_itinerary:

        st.success("Your travel itinerary is ready!")

        st.markdown(
            st.session_state.generated_itinerary
        )

else:

    st.info(
        "Please submit your travel preferences first."
    ) 

# ----------------------------------
# LIVE WEATHER INTEGRATION
# ----------------------------------

st.divider()

st.header("🌤️ Destination Weather Forecast")

details = st.session_state.trip_details

if details:

    st.write(
        "Check current weather conditions and "
        "the upcoming 7-day forecast for your destination."
    )

    weather_destination = st.text_input(
        "Enter destination for weather",
        value=details.get("destination", ""),
        placeholder="Example: Manali, Goa, Jaipur",
        key="weather_destination"
    )

    if st.button(
        "🌤️ Check Live Weather",
        use_container_width=True
    ):

        if not weather_destination.strip():

            st.warning("Please enter a destination.")

        else:

            try:

                with st.spinner(
                    "Fetching live weather information..."
                ):

                    weather_result = get_weather(
                        weather_destination.strip()
                    )

                    st.session_state.weather_result = weather_result

                st.success("Weather information fetched successfully!")

            except Exception as e:

                handle_error(e, "Weather Information")


    # Display weather information

    if st.session_state.get("weather_result"):

        weather = st.session_state.weather_result

        location = weather["location"]
        current = weather["current"]
        daily = weather["daily"]

        st.subheader(
            f"📍 Weather in {location['name']}, {location['country']}"
        )

        weather_condition = get_weather_description(
            current["weather_code"]
        )

        st.markdown(f"### {weather_condition}")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Temperature",
            f"{current['temperature_2m']} °C"
        )

        col2.metric(
            "Feels Like",
            f"{current['apparent_temperature']} °C"
        )

        col3.metric(
            "Humidity",
            f"{current['relative_humidity_2m']}%"
        )

        col4, col5 = st.columns(2)

        col4.metric(
            "Wind Speed",
            f"{current['wind_speed_10m']} km/h"
        )

        col5.metric(
            "Weather",
            weather_condition
        )

        st.caption(
            f"Last weather update: {current['time']}"
        )

        st.divider()

        st.subheader("📅 7-Day Weather Forecast")

        forecast_rows = []

        for i in range(len(daily["time"])):

            forecast_rows.append({
                "Date": daily["time"][i],
                "Weather": get_weather_description(
                    daily["weather_code"][i]
                ),
                "Max Temperature": (
                    f"{daily['temperature_2m_max'][i]} °C"
                ),
                "Min Temperature": (
                    f"{daily['temperature_2m_min'][i]} °C"
                ),
                "Rain Probability": (
                    f"{daily['precipitation_probability_max'][i]}%"
                )
            })

        st.dataframe(
            forecast_rows,
            use_container_width=True,
            hide_index=True
        )

        st.info(
            "Weather forecasts are estimates and may change. "
            "Check again before travelling."
        )

else:

    st.info(
        "Please submit your travel preferences first."
    )


# ----------------------------------
# NEARBY TOURIST ATTRACTIONS
# ----------------------------------

st.divider()

st.header("📍 Nearby Tourist Attractions")

details = st.session_state.trip_details

if details:

    st.write(
        "Discover popular tourist attractions, museums, "
        "historical places, and viewpoints near your destination."
    )

    attraction_destination = st.text_input(
        "Enter destination to explore attractions",
        value=details.get("destination", ""),
        placeholder="Example: Varanasi, Manali, Jaipur",
        key="attraction_destination"
    )

    if st.button(
        "📍 Find Nearby Attractions",
        use_container_width=True
    ):

        if not attraction_destination.strip():

            st.warning("Please enter a destination.")

        else:

            try:

                with st.spinner(
                    "Searching for nearby tourist attractions..."
                ):

                    result = get_nearby_attractions(
                        attraction_destination.strip(),
                        radius=10000
                    )

                    if not result["attractions"]:
                        raise ValueError(
                            "No attractions found near this destination."
                        )

                    st.session_state.attractions_result = result

                st.success(
                    "Nearby attractions found successfully!"
                )

            except Exception as e:

                handle_error(e, "Nearby Attractions")


    # Display attraction results

    if st.session_state.attractions_result:

        result = st.session_state.attractions_result

        attractions = result["attractions"]

        st.subheader(
            f"🎯 Attractions near {result['destination']}"
        )

        st.metric(
            "Total Attractions Found",
            len(attractions)
        )

        # Display attraction details

        for index, attraction in enumerate(attractions, start=1):

            with st.expander(
                f"{index}. {attraction['name']} "
                f"({attraction['category']})"
            ):

                st.write(
                    f"**Category:** {attraction['category']}"
                )

                if attraction["address"]:

                    st.write(
                        f"**Address:** {attraction['address']}"
                    )

                if attraction["description"]:

                    st.write(
                        f"**Description:** {attraction['description']}"
                    )

                if attraction["website"]:

                    st.markdown(
                        f"[🌐 Visit Website]({attraction['website']})"
                    )

                st.caption(
                    f"Coordinates: "
                    f"{attraction['latitude']}, "
                    f"{attraction['longitude']}"
                )

        # Interactive attractions map

        st.divider()

        st.subheader("🗺️ Attractions Map")

        attraction_map = folium.Map(
            location=[
                result["latitude"],
                result["longitude"]
            ],
            zoom_start=12
        )

        # Destination marker

        folium.Marker(
            location=[
                result["latitude"],
                result["longitude"]
            ],
            popup="Destination",
            tooltip=result["destination"],
            icon=folium.Icon(color="red", icon="home")
        ).add_to(attraction_map)

        # Attraction markers

        for attraction in attractions:

            folium.Marker(
                location=[
                    attraction["latitude"],
                    attraction["longitude"]
                ],
                popup=(
                    f"{attraction['name']} "
                    f"({attraction['category']})"
                ),
                tooltip=attraction["name"],
                icon=folium.Icon(
                    color="blue",
                    icon="map-marker"
                )
            ).add_to(attraction_map)

        st_folium(
            attraction_map,
            width=None,
            height=500,
            key="nearby_attractions_map"
        )

        st.caption(
            "Attraction information is sourced from "
            "OpenStreetMap. Availability and completeness may vary."
        )

    else:

        st.info(
            "Click the button to discover nearby attractions."
        )

else:

    st.info(
        "Please submit your travel preferences first."
    )

# ----------------------------------
# AI BUDGET PLANNER
# ----------------------------------

st.divider()

st.header("💰 AI Travel Budget Planner")

details = st.session_state.trip_details

if details:

    st.write(
        "Calculate your travel budget and understand "
        "how much to allocate to each expense category."
    )

    if st.button(
        "💰 Calculate My Travel Budget",
        use_container_width=True
    ):

        try:
            # Calculate trip duration
            start_date = date.fromisoformat(details["start_date"])
            end_date = date.fromisoformat(details["end_date"])

            total_days = (end_date - start_date).days + 1

            # Calculate budget
            budget_result = calculate_budget(
                total_budget=details["budget"],
                travelers=details["travelers"],
                total_days=total_days,
                travel_style=details["travel_style"]
            )

            st.session_state.budget_plan = budget_result

        except Exception as e:

            st.error(f"Budget calculation failed: {str(e)}")

    # Display budget results
    if st.session_state.budget_plan:

        result = st.session_state.budget_plan

        st.success("Your budget breakdown is ready!")

        st.subheader("📊 Budget Overview")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Budget",
            f"₹{result['total_budget']:,}"
        )

        col2.metric(
            "Per Person",
            f"₹{result['per_person_budget']:,}"
        )

        col3.metric(
            "Per Day",
            f"₹{result['per_day_budget']:,}"
        )

        st.subheader("Expense Breakdown")

        budget_rows = []

        for category, values in result["budget_breakdown"].items():

            budget_rows.append({
                "Category": category,
                "Allocation": f"{values['percentage']}%",
                "Estimated Amount": f"₹{values['amount']:,}"
            })

        st.table(budget_rows)

        st.subheader("Budget Allocation Chart")

        chart_data = {
            category: values["amount"]
            for category, values in result["budget_breakdown"].items()
        }

        st.bar_chart(chart_data)

        st.info(
            "These amounts are suggested budget allocations, "
            "not confirmed market prices. Actual expenses may vary "
            "depending on your destination and travel choices."
        )

else:

    st.info("Please submit your travel preferences first.") 
# ----------------------------------
# INTERACTIVE MAP INTEGRATION
# ----------------------------------

st.divider()
st.header("🗺️ Interactive Travel Map")

details = st.session_state.trip_details

if details:

    st.write(
        "View your starting location, destination, "
        "and driving route on an interactive map."
    )

    # Starting location from trip details.
    start_location = details["starting_location"]

    st.text_input(
        "Starting Location",
        value=start_location,
        disabled=True
    )

    # User can enter or change the destination.
    destination = st.text_input(
        "Enter Destination for Map",
        value=details.get("destination", ""),
        key="map_destination"
    )

    if st.button(
        "🗺️ Show My Travel Route",
        use_container_width=True
    ):

        if not destination.strip():
            st.warning("Please enter a destination.")

        else:
            try:
                with st.spinner(
                    "Finding locations and creating your route..."
                ):
                    result = create_route_map(
                        start_location=start_location,
                        destination=destination
                    )

                    st.session_state.route_map_result = result

            except Exception as e:
                st.error(f"Unable to create map: {str(e)}")

    # Display map and route details.
    if st.session_state.route_map_result:

        result = st.session_state.route_map_result

        st.success("Your travel route is ready!")

        col1, col2 = st.columns(2)

        col1.metric(
            "Driving Distance",
            f"{result['distance_km']} km"
        )

        col2.metric(
            "Estimated Driving Time",
            f"{result['duration_hours']} hours"
        )

        st.subheader("Your Travel Route")

        # st_folium(
        #     result["map"],
        #     width=None,
        #     height=500,
        #     key="travel_route_map"
        # ) 
        st_folium(
            result["map"],
            width=1200,
            height=600,
            returned_objects=[],
            key="travel_route_map"
        )

else:
    st.info("Please submit your travel preferences first.")  


# ----------------------------------
# STEP 10: FINAL TRIP PLANNER DASHBOARD
# ----------------------------------

st.divider()
st.title("🌍 Your AI Smart Trip Planner Dashboard")

details = st.session_state.trip_details

if details:

    st.write(
        "Here is your complete trip information "
        "and all AI-generated travel results."
    )

    # ----------------------------------
    # TRIP OVERVIEW
    # ----------------------------------

    st.header("📋 Trip Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Travelers",
        details["travelers"]
    )

    col2.metric(
        "Total Budget",
        f"₹{details['budget']:,}"
    )

    col3.metric(
        "Travel Style",
        details["travel_style"]
    )

    st.write("**Starting Location:**", details["starting_location"])

    st.write(
        "**Destination:**",
        details.get("destination") or "AI recommended destination"
    )

    st.write("**Departure Date:**", details["start_date"])
    st.write("**Return Date:**", details["end_date"])

    st.write("**Interests:**", details["interests"])

    st.divider()

    # ----------------------------------


# ----------------------------------
# PROFESSIONAL DASHBOARD HEADER
# ----------------------------------



    # AI RESULTS TABS
    # ----------------------------------
    
    

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📍 Destinations",
        "🔎 Travel Research",
        "🗓️ Itinerary",
        "💰 Budget",
        "🗺️ Travel Map"
    ])

    # Destination recommendations
    with tab1:

        st.subheader("AI Destination Recommendations")

        if st.session_state.destination_recommendations:
            st.markdown(
                st.session_state.destination_recommendations
            )
        else:
            st.info("Generate destination recommendations first.")

    # Travel research
    with tab2:

        st.subheader("Destination Research")

        if st.session_state.research_results:
            st.markdown(
                st.session_state.research_results
            )
        else:
            st.info("Run AI travel research first.")

    # Itinerary
    with tab3:
        st.subheader("🗓️ Your Trip Itinerary")
    
        itinerary = st.session_state.generated_itinerary
    
        if itinerary:
    
            # Display itinerary
            st.markdown(itinerary)
    
            st.divider()
    
            # Download itinerary
            st.download_button(
                label="📥 Download Your Itinerary",
                data=str(itinerary),
                file_name="AI_Trip_Planner_Itinerary.txt",
                mime="text/plain"
            )
    
        else:
            st.info("Generate your itinerary first.")

    # Budget

    with tab4:
    
        st.subheader("💰 Your Trip Budget Plan")
    
        budget_data = st.session_state.budget_plan
    
        if budget_data:
    
            # Overall budget information
            col1, col2, col3 = st.columns(3)
    
            col1.metric(
                "Total Budget",
                f"₹{budget_data['total_budget']:,}"
            )
    
            col2.metric(
                "Per Person",
                f"₹{budget_data['per_person_budget']:,}"
            )
    
            col3.metric(
                "Per Day",
                f"₹{budget_data['per_day_budget']:,}"
            )
    
            st.write(f"**Travelers:** {budget_data['travelers']}")
            st.write(f"**Total Days:** {budget_data['total_days']}")
            st.write(f"**Travel Style:** {budget_data['travel_style']}")
    
            st.divider()
    
            st.subheader("Budget Breakdown")
    
            breakdown = budget_data["budget_breakdown"]
    
            # Create a proper table
            budget_rows = []
    
            for category, values in breakdown.items():
    
                budget_rows.append({
                    "Category": category,
                    "Percentage": f"{values['percentage']}%",
                    "Allocated Amount": f"₹{values['amount']:,}"
                })
    
            import pandas as pd
    
            budget_df = pd.DataFrame(budget_rows)
    
            st.dataframe(
                budget_df,
                use_container_width=True,
                hide_index=True
            )
    
            # Budget allocation chart
            st.subheader("📊 Budget Distribution")
    
            chart_data = pd.DataFrame({
                "Category": list(breakdown.keys()),
                "Amount": [
                    values["amount"]
                    for values in breakdown.values()
                ]
            })
    
            st.bar_chart(
                chart_data.set_index("Category")
            )
    
        else:
    
            st.info("Generate your budget plan first.")

    
    # with tab5:
    
    #     st.subheader("🗺️ Dashboard Map Debug")
    
    #     map_result = st.session_state.get("route_map_result")
    
    #     st.write("Map result exists:", map_result is not None)
    
    #     if map_result:
    
    #         st.write("Map object:", map_result.get("map"))
    
    #         st.write("Distance:", map_result.get("distance_km"))
    
    #         st.write("Duration:", map_result.get("duration_hours"))
    
    #     else:
    
    #         st.warning("No map result found in session state.")
    with tab5:

        st.subheader("Your Interactive Travel Route")

        if st.session_state.route_map_result:

            map_result = st.session_state.route_map_result

            col1, col2 = st.columns(2)

            col1.metric(
                "Driving Distance",
                f"{map_result['distance_km']} km"
            )

            col2.metric(
                "Estimated Driving Time",
                f"{map_result['duration_hours']} hours"
            )

            st_folium(
                map_result["map"],
                width=1200,
                height=600,
                returned_objects=[],
                key="dashboard_travel_route_map"
            )

        else:
            st.info("Generate your travel route first.")

else:

    st.info(
        "Please submit your travel preferences "
        "to view your trip dashboard."
    )

# ----------------------------------
# DOWNLOAD COMPLETE TRIP REPORT
# ----------------------------------

st.divider()
st.header("📄 Download Your Trip Report")

if (
    st.session_state.trip_details
    and st.session_state.generated_itinerary
):

    pdf_file = generate_trip_pdf(
        st.session_state.trip_details,
        st.session_state.generated_itinerary,
        st.session_state.budget_plan
    )

    st.download_button(
        label="📥 Download Trip Report (PDF)",
        data=pdf_file,
        file_name="AI_Smart_Trip_Report.pdf",
        mime="application/pdf"
    )

else:
    st.info("Generate your trip details and itinerary first.")


# ----------------------------------
# AI TRAVEL ASSISTANT
# ----------------------------------

st.divider()

st.header("🤖 AI Travel Assistant")

st.write(
    "Ask me anything about your trip, destination, "
    "itinerary, weather or travel budget!"
)

# Check whether trip details are available
if st.session_state.trip_details:

    details = st.session_state.trip_details

    # Prepare trip context
    trip_context = f"""
    Starting Location: {details.get('starting_location')}
    Destination: {details.get('destination')}
    Start Date: {details.get('start_date')}
    End Date: {details.get('end_date')}
    Travelers: {details.get('travelers')}
    Budget: {details.get('budget')}
    Travel Style: {details.get('travel_style')}
    Interests: {details.get('interests')}
    Special Requests: {details.get('special_requests')}

    Generated Itinerary:
    {st.session_state.generated_itinerary}

    Budget Plan:
    {st.session_state.budget_plan}
    """

    # Clear chat button
    if st.button("🗑️ Clear Chat"):
        st.session_state.chat_history = []
        st.rerun()

    # Display previous messages
    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    user_message = st.chat_input(
        "Ask something about your trip..."
    )

    if user_message:

        # Display user message
        with st.chat_message("user"):
            st.markdown(user_message)

        # Save user message
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_message
        })

        # Generate AI response
        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                try:

                    response = get_chat_response(
                        user_message=user_message,
                        chat_history=st.session_state.chat_history[:-1],
                        trip_context=trip_context
                    )

                    st.markdown(response)

                    # Save assistant response
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": response
                    })

                except Exception as e:

                    handle_error(
                        e,
                        "AI Travel Assistant"
                    )

else:

    st.info(
        "Please enter your trip details and generate "
        "a trip plan before using the AI Travel Assistant."
    )



# ----------------------------------
# HOTEL RECOMMENDATIONS
# ----------------------------------

st.divider()
st.header("🏨 Hotel Recommendations")

if st.session_state.trip_details:

    details = st.session_state.trip_details

    if st.button("🔍 Find Hotels", key="find_hotels"):

        with st.spinner("Finding and organizing hotels..."):

            try:
                result = get_hotel_recommendations(
                    destination=details.get("destination"),
                    budget=details.get("budget"),
                    travelers=details.get("travelers")
                )

                st.session_state.hotel_results = result

            except Exception as e:
                handle_error(e, "Hotel Recommendations")

    if st.session_state.hotel_results:

        hotels = st.session_state.hotel_results.get(
            "hotels", []
        )

        if hotels:

            st.success(f"Found {len(hotels)} hotel recommendations!")

            for index, hotel in enumerate(hotels, start=1):

                with st.container(border=True):

                    st.subheader(
                        f"{index}. {hotel.get('name', 'Hotel')}"
                    )

                    st.write(
                        f"📍 **Location:** "
                        f"{hotel.get('location', 'Not available')}"
                    )

                    st.write(
                        f"💰 **Price:** "
                        f"{hotel.get('price', 'Not available')}"
                    )

                    st.write(
                        f"⭐ **Rating:** "
                        f"{hotel.get('rating', 'Not available')}"
                    )

                    st.write(
                        f"📝 **Description:** "
                        f"{hotel.get('description', 'Not available')}"
                    )

                    facilities = hotel.get("facilities", [])

                    if facilities:
                        st.write("**Facilities:**")
                        st.write(" | ".join(facilities))

                    booking_url = hotel.get("booking_url", "")

                    if booking_url.startswith(("https://", "http://")):
                        st.markdown(
                            f"[🌐 View Hotel / Booking Website]({booking_url})"
                        )

        else:
            st.warning("No structured hotel recommendations found.")

else:
    st.info("Please enter your trip details first.")

# ----------------------------------
# FLIGHT RECOMMENDATIONS
# ----------------------------------

st.divider()
st.header("✈️ Flight Recommendations")

if st.session_state.trip_details:

    details = st.session_state.trip_details

    if st.button("🔍 Find Flights", key="find_flights"):

        with st.spinner("Finding and organizing flights..."):

            try:
                result = get_flight_recommendations(
                    starting_location=details.get("starting_location"),
                    destination=details.get("destination"),
                    start_date=details.get("start_date"),
                    travelers=details.get("travelers")
                )

                st.session_state.flight_results = result

            except Exception as e:
                handle_error(e, "Flight Recommendations")

    if st.session_state.flight_results:

        flights = st.session_state.flight_results.get(
            "flights", []
        )

        if flights:

            st.success(
                f"Found {len(flights)} flight recommendations!"
            )

            for index, flight in enumerate(flights, start=1):

                with st.container(border=True):

                    col1, col2 = st.columns([5, 1])

                    with col1:
                        st.subheader(
                            f"✈️ {flight.get('airline', 'Airline')}"
                        )

                    with col2:
                        st.markdown(f"**{index:02d}**")

                    st.write(
                        f"🛫 **Departure:** "
                        f"{flight.get('departure', 'Not available')}"
                    )

                    st.write(
                        f"🛬 **Arrival:** "
                        f"{flight.get('arrival', 'Not available')}"
                    )

                    st.write(
                        f"⏱️ **Duration:** "
                        f"{flight.get('duration', 'Not available')}"
                    )

                    st.write(
                        f"🔄 **Stops:** "
                        f"{flight.get('stops', 'Not available')}"
                    )

                    st.write(
                        f"💰 **Approximate Fare:** "
                        f"{flight.get('price', 'Not available')}"
                    )

                    st.write(
                        f"📝 **Details:** "
                        f"{flight.get('description', 'Not available')}"
                    )

                    booking_url = flight.get("booking_url", "")

                    if booking_url.startswith(("https://", "http://")):
                        st.markdown(
                            f"[🌐 View Flight / Booking Website]({booking_url})"
                        )

        else:
            st.warning("No structured flight recommendations found.")

else:
    st.info("Please enter your trip details first.")


# ----------------------------------
# DESTINATION IMAGE GALLERY
# ----------------------------------

st.divider()
st.header("📸 Destination Image Gallery")

if st.session_state.trip_details:

    destination = st.session_state.trip_details.get("destination")

    if st.button("🖼️ Explore Destination Images", key="load_destination_images"):

        with st.spinner("Finding beautiful destination images..."):

            try:
                images = get_destination_images(
                    destination,
                    limit=8
                )

                st.session_state.destination_images = images

            except Exception as e:
                handle_error(e, "Destination Image Gallery")

    if st.session_state.destination_images:

        images = st.session_state.destination_images

        if images:

            st.success(f"Found {len(images)} destination images!")

            # Display images in two columns
            for i in range(0, len(images), 2):

                cols = st.columns(2)

                for j, col in enumerate(cols):

                    image_index = i + j

                    if image_index >= len(images):
                        break

                    image = images[image_index]

                    with col:

                        st.image(
                            image["image_url"],
                            use_container_width=True
                        )

                        st.markdown(
                            f"**{image['title'].replace('File:', '')}**"
                        )

                        st.caption(
                            f"Artist: {image['artist']} | "
                            f"License: {image['license']}"
                        )

                        if image["source_url"]:
                            st.markdown(
                                f"[View Original Image]({image['source_url']})"
                            )

        else:
            st.warning("No destination images were found.")

else:
    st.info("Please enter your trip details first.")
