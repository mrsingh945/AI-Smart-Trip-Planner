
import os
import time
from pathlib import Path

import requests
import folium

from dotenv import load_dotenv
from geopy.geocoders import Nominatim


# Load .env from the project root directory.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env", override=True)


def get_coordinates(location):
    """
    Convert a place name into latitude and longitude.
    """

    geolocator = Nominatim(
        user_agent="ai_smart_trip_planner"
    )

    result = geolocator.geocode(
        location,
        timeout=15
    )

    if result is None:
        raise ValueError(
            f"Could not find location: {location}"
        )

    return result.latitude, result.longitude


def create_route_map(start_location, destination):
    """
    Generate an interactive driving route map.
    """

    api_key = os.getenv(
        "OPENROUTESERVICE_API_KEY", ""
    ).strip()

    if not api_key:
        raise ValueError(
            "OpenRouteService API key not found in .env."
        )

    if not start_location or not destination:
        raise ValueError(
            "Starting location and destination are required."
        )

    try:
        # Get starting coordinates.
        start_lat, start_lon = get_coordinates(
            start_location
        )

        time.sleep(1)

        # Get destination coordinates.
        dest_lat, dest_lon = get_coordinates(
            destination
        )

        # API expects [longitude, latitude].
        start_coords = [start_lon, start_lat]
        dest_coords = [dest_lon, dest_lat]

        # Current HeiGIT API endpoint.
        url = (
            "https://api.heigit.org/openrouteservice/"
            "v2/directions/driving-car/geojson"
        )

        headers = {
            "Authorization": api_key,
            "Content-Type": "application/json"
        }

        payload = {
            "coordinates": [
                start_coords,
                dest_coords
            ]
        }

        # Request driving directions.
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=30
        )

        if not response.ok:
            raise RuntimeError(
                f"OpenRouteService returned "
                f"HTTP {response.status_code}: "
                f"{response.text}"
            )

        route = response.json()

        if not route.get("features"):
            raise ValueError(
                "No route found between these locations."
            )

        # Extract route details.
        feature = route["features"][0]
        summary = feature["properties"]["summary"]

        distance_km = round(
            summary["distance"] / 1000, 2
        )

        duration_hours = round(
            summary["duration"] / 3600, 2
        )

        # Create Folium map.
        midpoint = [
            (start_lat + dest_lat) / 2,
            (start_lon + dest_lon) / 2
        ]

        route_map = folium.Map(
            location=midpoint,
            zoom_start=6
        )

        # Starting marker.
        folium.Marker(
            [start_lat, start_lon],
            popup=f"Starting Location: {start_location}",
            tooltip="Starting Location",
            icon=folium.Icon(
                color="green",
                icon="play"
            )
        ).add_to(route_map)

        # Destination marker.
        folium.Marker(
            [dest_lat, dest_lon],
            popup=f"Destination: {destination}",
            tooltip="Destination",
            icon=folium.Icon(
                color="red",
                icon="flag"
            )
        ).add_to(route_map)

        # Draw driving route.
        folium.GeoJson(
            feature["geometry"],
            name="Driving Route",
            style_function=lambda feature: {
                "color": "blue",
                "weight": 5,
                "opacity": 0.8
            }
        ).add_to(route_map)

        folium.LayerControl().add_to(route_map)

        route_map.fit_bounds([
            [start_lat, start_lon],
            [dest_lat, dest_lon]
        ])

        return {
            "map": route_map,
            "distance_km": distance_km,
            "duration_hours": duration_hours
        }

    except requests.exceptions.RequestException as e:
        raise RuntimeError(
            f"Network request failed: {str(e)}"
        ) from e

    except Exception as e:
        raise RuntimeError(
            f"Unable to create map: {str(e)}"
        ) from e
