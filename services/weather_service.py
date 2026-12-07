
import requests


# ----------------------------------
# WEATHER CODE DESCRIPTIONS
# ----------------------------------

WEATHER_CODES = {
    0: "Clear Sky",
    1: "Mainly Clear",
    2: "Partly Cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing Rime Fog",
    51: "Light Drizzle",
    53: "Moderate Drizzle",
    55: "Dense Drizzle",
    61: "Slight Rain",
    63: "Moderate Rain",
    65: "Heavy Rain",
    71: "Slight Snow",
    73: "Moderate Snow",
    75: "Heavy Snow",
    80: "Slight Rain Showers",
    81: "Moderate Rain Showers",
    82: "Violent Rain Showers",
    95: "Thunderstorm",
    96: "Thunderstorm with Hail",
    99: "Heavy Thunderstorm with Hail"
}


def get_weather_description(code):
    return WEATHER_CODES.get(code, "Unknown Weather")


# ----------------------------------
# GET DESTINATION COORDINATES
# ----------------------------------

def get_coordinates(destination):

    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": destination,
        "count": 1,
        "language": "en",
        "format": "json"
    }

    response = requests.get(
        url,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    results = response.json().get("results", [])

    if not results:
        raise ValueError(
            f"Location '{destination}' was not found."
        )

    location = results[0]

    return {
        "name": location["name"],
        "country": location.get("country", ""),
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "timezone": location.get("timezone", "auto")
    }


# ----------------------------------
# GET CURRENT WEATHER AND FORECAST
# ----------------------------------

def get_weather(destination):

    location = get_coordinates(destination)

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "weather_code,"
            "wind_speed_10m"
        ),
        "daily": (
            "weather_code,"
            "temperature_2m_max,"
            "temperature_2m_min,"
            "precipitation_probability_max,"
            "sunrise,"
            "sunset"
        ),
        "forecast_days": 7,
        "timezone": location["timezone"]
    }

    response = requests.get(
        url,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    weather_data = response.json()

    if "current" not in weather_data:
        raise ValueError("Weather data is unavailable.")

    return {
        "location": location,
        "current": weather_data["current"],
        "current_units": weather_data["current_units"],
        "daily": weather_data["daily"],
        "daily_units": weather_data["daily_units"]
    }
