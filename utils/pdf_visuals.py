
import requests
import streamlit as st
import tempfile
import os

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager


@st.cache_data(ttl=86400)
def fetch_destination_image(destination):
    """
    Fetch a destination image using Wikimedia Commons.
    Returns image bytes and image title.
    """

    try:
        url = "https://commons.wikimedia.org/w/api.php"

        params = {
            "action": "query",
            "generator": "search",
            "gsrsearch": f"filetype:bitmap {destination} travel",
            "gsrnamespace": 6,
            "gsrlimit": 5,
            "prop": "imageinfo",
            "iiprop": "url",
            "iiurlwidth": 1000,
            "format": "json"
        }

        response = requests.get(
            url,
            params=params,
            headers={"User-Agent": "AISmartTripPlanner/1.0"},
            timeout=20
        )

        response.raise_for_status()

        pages = response.json().get("query", {}).get("pages", {})

        for page in pages.values():
            image_info = page.get("imageinfo", [])

            if not image_info:
                continue

            image_url = image_info[0].get("thumburl") or image_info[0].get("url")

            if not image_url:
                continue

            image_response = requests.get(
                image_url,
                headers={"User-Agent": "AISmartTripPlanner/1.0"},
                timeout=20
            )

            image_response.raise_for_status()

            content_type = image_response.headers.get("Content-Type", "")

            if not content_type.startswith("image/"):
                continue

            return image_response.content, page.get("title", destination)

        return None, None

    except Exception as e:
        print(f"Destination image error: {e}")
        return None, None


def capture_folium_map(map_object):
    """
    Capture a screenshot of a Folium map using headless Chrome.
    """

    driver = None
    html_path = None

    try:
        if map_object is None:
            return None

        options = Options()
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1400,1000")

        driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=options
        )

        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".html",
            delete=False,
            encoding="utf-8"
        ) as html_file:

            html_file.write(map_object.get_root().render())
            html_path = html_file.name

        driver.get("file:///" + html_path.replace("\\", "/"))

        # Allow map tiles to load
        driver.implicitly_wait(5)

        import time
        time.sleep(5)

        screenshot_path = tempfile.mktemp(suffix=".png")

        driver.save_screenshot(screenshot_path)

        return screenshot_path

    except Exception as e:
        print(f"Map screenshot error: {e}")
        return None

    finally:
        if driver:
            driver.quit()

        if html_path and os.path.exists(html_path):
            os.remove(html_path)
