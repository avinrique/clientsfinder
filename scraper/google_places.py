import os
import time
import requests
from config import GOOGLE_API_KEY
from scraper.website_checker import is_directory_url

NEARBY_SEARCH_URL = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
DETAIL_URL = "https://maps.googleapis.com/maps/api/place/details/json"
PHOTO_URL = "https://maps.googleapis.com/maps/api/place/photo"

# Bangalore center coordinates
BANGALORE_LAT = 12.9716
BANGALORE_LNG = 77.5946

IMAGES_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "images")


def search_places(category, area, radius=3000):
    """Search Google Places for businesses in a given area of Bangalore."""
    if not GOOGLE_API_KEY or GOOGLE_API_KEY == "your_google_api_key_here":
        print("ERROR: Set GOOGLE_API_KEY in .env")
        return []

    query = f"{category} in {area}, Bangalore"
    results = []
    seen_ids = set()

    params = {
        "location": f"{BANGALORE_LAT},{BANGALORE_LNG}",
        "radius": radius,
        "keyword": query,
        "key": GOOGLE_API_KEY,
    }

    while True:
        resp = requests.get(NEARBY_SEARCH_URL, params=params, timeout=15)
        data = resp.json()

        if data.get("status") not in ("OK", "ZERO_RESULTS"):
            print(f"  API error: {data.get('status')} - {data.get('error_message', '')}")
            break

        for place in data.get("results", []):
            pid = place.get("place_id")
            if pid and pid not in seen_ids:
                seen_ids.add(pid)
                results.append(_parse_place(place, category, area))

        next_token = data.get("next_page_token")
        if not next_token:
            break

        time.sleep(2)  # Google requires delay before using next_page_token
        params = {"pagetoken": next_token, "key": GOOGLE_API_KEY}

    time.sleep(0.2)  # Rate limit
    return results


def get_place_details(place_id):
    """Get website and phone from Place Details API."""
    if not GOOGLE_API_KEY or GOOGLE_API_KEY == "your_google_api_key_here":
        return {}

    params = {
        "place_id": place_id,
        "fields": "website,formatted_phone_number,url,photos",
        "key": GOOGLE_API_KEY,
    }
    resp = requests.get(DETAIL_URL, params=params, timeout=15)
    data = resp.json()
    time.sleep(0.2)

    result = data.get("result", {})
    photo_ref = ""
    photos = result.get("photos", [])
    if photos:
        photo_ref = photos[0].get("photo_reference", "")

    return {
        "website": result.get("website", ""),
        "phone": result.get("formatted_phone_number", ""),
        "maps_url": result.get("url", ""),
        "photo_reference": photo_ref,
    }


def download_place_photo(photo_reference, business_id, max_width=600):
    """Download a place photo using the photo_reference."""
    if not GOOGLE_API_KEY or not photo_reference:
        return ""

    os.makedirs(IMAGES_DIR, exist_ok=True)

    params = {
        "maxwidth": max_width,
        "photo_reference": photo_reference,
        "key": GOOGLE_API_KEY,
    }
    try:
        resp = requests.get(PHOTO_URL, params=params, timeout=15)
        if resp.status_code == 200 and resp.headers.get("content-type", "").startswith("image"):
            filename = f"{business_id}.jpg"
            filepath = os.path.join(IMAGES_DIR, filename)
            with open(filepath, "wb") as f:
                f.write(resp.content)
            return f"images/{filename}"
    except Exception as e:
        print(f"  Photo download error: {e}")
    return ""


def _parse_place(place, category, area):
    # Extract first photo reference from search results
    photo_ref = ""
    photos = place.get("photos", [])
    if photos:
        photo_ref = photos[0].get("photo_reference", "")

    return {
        "name": place.get("name", ""),
        "category": category,
        "address": place.get("vicinity", ""),
        "area": area,
        "place_id": place.get("place_id", ""),
        "rating": place.get("rating"),
        "maps_url": "",
        "website": "",
        "phone": "",
        "photo_reference": photo_ref,
    }


def enrich_with_details(places):
    """Fetch details (website, phone) for each place."""
    for place in places:
        if place.get("place_id"):
            details = get_place_details(place["place_id"])
            place["website"] = details.get("website", "")
            place["phone"] = details.get("phone", "")
            place["maps_url"] = details.get("maps_url", "")
            if not place.get("photo_reference"):
                place["photo_reference"] = details.get("photo_reference", "")
            place["has_website"] = bool(
                place["website"] and not is_directory_url(place["website"])
            )
        else:
            place["has_website"] = False
    return places
