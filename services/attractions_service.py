
import requests


# ----------------------------------
# GET DESTINATION COORDINATES
# ----------------------------------

def get_attraction_coordinates(destination):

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
        timeout=20
    )

    response.raise_for_status()

    results = response.json().get("results", [])

    if not results:
        raise ValueError(
            f"Could not find location: {destination}"
        )

    location = results[0]

    return (
        location["latitude"],
        location["longitude"],
        location["name"]
    )


# ----------------------------------
# FIND NEARBY TOURIST ATTRACTIONS
# ----------------------------------

def get_nearby_attractions(destination, radius=10000):

    latitude, longitude, location_name = (
        get_attraction_coordinates(destination)
    )

    # Overpass API query
    query = f"""
    [out:json][timeout:30];
    (
      node["tourism"~"attraction|museum|viewpoint|gallery|artwork"]
      (around:{radius},{latitude},{longitude});

      way["tourism"~"attraction|museum|viewpoint|gallery|artwork"]
      (around:{radius},{latitude},{longitude});

      relation["tourism"~"attraction|museum|viewpoint|gallery|artwork"]
      (around:{radius},{latitude},{longitude});

      node["historic"]
      (around:{radius},{latitude},{longitude});

      way["historic"]
      (around:{radius},{latitude},{longitude});
    );
    out center tags;
    """

    # Alternative Overpass API servers
    overpass_urls = [
        "https://overpass.kumi.systems/api/interpreter",
        "https://overpass.private.coffee/api/interpreter",
        "https://overpass-api.de/api/interpreter"
    ]

    headers = {
        "User-Agent": "AI-Smart-Trip-Planner/1.0",
        "Accept": "application/json"
    }

    elements = []
    last_error = None

    # Try each server
    for url in overpass_urls:

        try:

            response = requests.post(
                url,
                data={"data": query},
                headers=headers,
                timeout=60
            )

            response.raise_for_status()

            elements = response.json().get("elements", [])

            print(f"Successfully connected to: {url}")

            break

        except requests.RequestException as e:

            last_error = e

            print(f"Overpass server failed: {url} - {e}")

    else:

        raise RuntimeError(
            f"All Overpass API servers failed. Last error: {last_error}"
        )

    # Process attractions
    attractions = []

    seen_names = set()

    for element in elements:

        tags = element.get("tags", {})

        name = tags.get("name")

        if not name or name.lower() in seen_names:
            continue

        lat = element.get("lat")
        lon = element.get("lon")

        if lat is None or lon is None:

            center = element.get("center", {})

            lat = center.get("lat")
            lon = center.get("lon")

        if lat is None or lon is None:
            continue

        category = (
            tags.get("tourism")
            or tags.get("historic")
            or "Attraction"
        )

        attractions.append({
            "name": name,
            "category": category.replace("_", " ").title(),
            "latitude": lat,
            "longitude": lon,
            "address": tags.get("addr:full", ""),
            "website": tags.get("website", ""),
            "description": tags.get("description", "")
        })

        seen_names.add(name.lower())

    # Return results
    return {
        "destination": location_name,
        "latitude": latitude,
        "longitude": longitude,
        "attractions": attractions
    }
