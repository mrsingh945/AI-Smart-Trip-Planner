
import requests
import re
import html


def clean_text(value):

    if not value:
        return "Not available"

    value = re.sub(r"<[^>]*>", "", value)
    return html.unescape(value).strip()


def get_destination_images(destination, limit=8):

    if not destination:
        raise ValueError("Destination is required.")

    url = "https://commons.wikimedia.org/w/api.php"

    headers = {
        "User-Agent": "AISmartTripPlanner/1.0 (travel gallery)"
    }

    # Try different search terms
    search_queries = [
        f"{destination} India",
        f"{destination} tourist places",
        f"{destination} landmarks",
        f"{destination} city"
    ]

    images = []
    seen_urls = set()

    try:

        for search_query in search_queries:

            params = {
                "action": "query",
                "generator": "search",
                "gsrsearch": search_query,
                "gsrnamespace": 6,
                "gsrlimit": limit,
                "prop": "imageinfo",
                "iiprop": "url|extmetadata",
                "iiurlwidth": 1000,
                "format": "json"
            }

            response = requests.get(
                url,
                params=params,
                headers=headers,
                timeout=20
            )

            response.raise_for_status()

            data = response.json()

            pages = data.get(
                "query", {}
            ).get("pages", {})

            for page in pages.values():

                image_info = page.get("imageinfo", [])

                if not image_info:
                    continue

                info = image_info[0]

                image_url = (
                    info.get("thumburl")
                    or info.get("url")
                )

                if not image_url or image_url in seen_urls:
                    continue

                seen_urls.add(image_url)

                metadata = info.get("extmetadata", {})

                images.append({
                    "title": page.get(
                        "title", "Destination Image"
                    ),
                    "image_url": image_url,
                    "source_url": info.get(
                        "descriptionurl", ""
                    ),
                    "artist": clean_text(
                        metadata.get(
                            "Artist", {}
                        ).get("value")
                    ),
                    "license": clean_text(
                        metadata.get(
                            "LicenseShortName", {}
                        ).get("value")
                    )
                })

                if len(images) >= limit:
                    return images

        return images

    except requests.RequestException as e:

        raise RuntimeError(
            f"Unable to fetch destination images: {e}"
        ) from e
