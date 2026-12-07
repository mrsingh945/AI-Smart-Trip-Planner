
from services.search_service import search_travel_info


def search_destination(query: str):
    """
    Search for destination information.
    """

    return search_travel_info(query)


def search_attractions(destination: str):
    """
    Find popular tourist attractions.
    """

    query = (
        f"Best tourist attractions and sightseeing "
        f"places in {destination}"
    )

    return search_travel_info(query)


def search_hotels(destination: str):
    """
    Find hotel and accommodation information.
    """

    query = (
        f"Popular hotels and accommodation options "
        f"in {destination}"
    )

    return search_travel_info(query)


def search_restaurants(destination: str):
    """
    Find popular restaurants and local food.
    """

    query = (
        f"Popular restaurants and famous local food "
        f"in {destination}"
    )

    return search_travel_info(query)
