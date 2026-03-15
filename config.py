import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
DB_PATH = os.path.join(os.path.dirname(__file__), "findclients.db")

BANGALORE_AREAS = [
    "Koramangala", "Indiranagar", "HSR Layout", "BTM Layout",
    "Jayanagar", "JP Nagar", "Whitefield", "Marathahalli",
    "MG Road", "Brigade Road", "Church Street", "Malleshwaram",
    "Basavanagudi", "Rajajinagar", "Sadashivanagar", "Yelahanka",
    "Electronic City", "Bannerghatta Road", "Sarjapur Road", "Hebbal",
]

CATEGORIES = [
    "restaurant", "cafe", "bakery", "salon", "spa", "beauty_parlour",
    "gym", "dental_clinic", "clinic", "boutique", "clothing_store",
    "grocery", "juice_shop", "sweet_shop", "cloud_kitchen",
]

CATEGORY_GROUPS = {
    "Food & Beverage": ["restaurant", "cafe", "bakery", "juice_shop", "sweet_shop", "cloud_kitchen"],
    "Beauty & Wellness": ["salon", "spa", "beauty_parlour"],
    "Health & Fitness": ["gym", "dental_clinic", "clinic"],
    "Retail": ["boutique", "clothing_store", "grocery"],
}

PRIORITIES = ["hot", "warm", "cold"]

DIRECTORY_DOMAINS = [
    "facebook.com", "instagram.com", "zomato.com", "swiggy.com",
    "justdial.com", "sulekha.com", "yelp.com", "tripadvisor.com",
    "google.com", "twitter.com", "linkedin.com", "youtube.com",
    "magicpin.in", "eazydiner.com", "dineout.co.in",
]


def get_category_group(category):
    for group, cats in CATEGORY_GROUPS.items():
        if category in cats:
            return group
    return "Other"
