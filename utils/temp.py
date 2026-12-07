
import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("OPENROUTESERVICE_API_KEY")

if not api_key:
    print("API key not found in .env")
    raise SystemExit

api_key = api_key.strip()

print("API key loaded:", True)
print("Key starts correctly:", api_key.startswith("ey"))
print("Key ends correctly:", api_key.endswith("0="))
print("Key length:", len(api_key))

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
        [49.867, 40.409],
        [49.855, 40.380]
    ]
}

response = requests.post(
    url,
    headers=headers,
    json=payload,
    timeout=30
)

print("HTTP Status:", response.status_code)
print("Response:", response.text[:1000])
