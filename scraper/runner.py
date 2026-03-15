"""
CLI runner for the scraper.

Usage:
    python3 -m scraper.runner --categories restaurant cafe --areas Koramangala Indiranagar
    python3 -m scraper.runner --all
"""
import argparse
import sys
import os
from urllib.parse import quote_plus

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config import BANGALORE_AREAS, CATEGORIES
from db.database import init_db, insert_business, query_one
from db.models import Business
from scraper.google_places import search_places, enrich_with_details


def run_scraper(categories, areas):
    init_db()
    total_found = 0
    total_no_website = 0

    for cat in categories:
        for area in areas:
            print(f"\nSearching: {cat} in {area}...")
            places = search_places(cat, area)
            print(f"  Found {len(places)} places")

            if not places:
                continue

            places = enrich_with_details(places)

            for p in places:
                existing = query_one(
                    "SELECT id FROM businesses WHERE google_place_id = ?",
                    (p["place_id"],),
                )
                if existing:
                    continue

                biz = Business(
                    name=p["name"],
                    category=p["category"],
                    address=p["address"],
                    area=p["area"],
                    phone=p.get("phone", ""),
                    has_website=p.get("has_website", False),
                    website_url=p.get("website", ""),
                    google_maps_url=p.get("maps_url", "") or f"https://www.google.com/maps/search/?api=1&query={quote_plus(p['name'] + ', ' + p['address'] + ', Bangalore')}",
                    google_place_id=p["place_id"],
                    google_rating=p.get("rating"),
                    source="google_places",
                )
                insert_business(biz)
                total_found += 1
                if not p.get("has_website"):
                    total_no_website += 1

    print(f"\nDone! Added {total_found} businesses ({total_no_website} without websites)")


def main():
    parser = argparse.ArgumentParser(description="Scrape Google Places for Bangalore businesses")
    parser.add_argument("--categories", nargs="+", default=["restaurant"])
    parser.add_argument("--areas", nargs="+", default=["Koramangala"])
    parser.add_argument("--all", action="store_true", help="Scrape all categories and areas")
    args = parser.parse_args()

    if args.all:
        cats = CATEGORIES
        areas = BANGALORE_AREAS
    else:
        cats = args.categories
        areas = args.areas

    run_scraper(cats, areas)


if __name__ == "__main__":
    main()
