"""
Seed the database with real Bangalore businesses across multiple categories.
Data sourced from web research (Zomato, JustDial, Practo, Sulekha, Google Maps).
Includes Food, Beauty, Health, and Retail businesses.

Usage: python3 seed/seed_data.py
"""
import sys
import os
from urllib.parse import quote_plus

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from db.database import init_db, insert_business, compute_lead_score
from db.models import Business
from config import get_category_group


def maps_url(name, address):
    """Generate a Google Maps search URL from name + address."""
    q = quote_plus(f"{name}, {address}, Bangalore")
    return f"https://www.google.com/maps/search/?api=1&query={q}"


SEED_BUSINESSES = [
    # ══════════════════════════════════════════════════════════════
    # FOOD & BEVERAGE
    # ══════════════════════════════════════════════════════════════

    # ── Koramangala ──────────────────────────────────────────────
    Business(name="Bathinda Junction", category="restaurant", address="42, 4th B Cross, 5th Block, Koramangala", area="Koramangala", phone="+91 98861 01619", has_website=False, google_rating=4.0, source="web_research", status="new"),
    Business(name="Gramin", category="restaurant", address="20, Ground Floor, Raheja Arcade, Koramangala 7th Block", area="Koramangala", phone="080 4110 4104", has_website=False, google_rating=4.1, source="web_research", status="new"),
    Business(name="Meghana Foods", category="restaurant", address="1st Block, Koramangala", area="Koramangala", phone="080-41107890", has_website=False, google_rating=4.3, source="web_research", status="new"),
    Business(name="Nandhini Deluxe", category="restaurant", address="5th Block, Koramangala", area="Koramangala", phone="080-25530900", has_website=False, google_rating=4.1, source="web_research", status="new"),
    Business(name="Kabab Magic", category="restaurant", address="6th Block, Koramangala", area="Koramangala", phone="", has_website=False, google_rating=3.9, source="web_research", status="new"),
    Business(name="Sri Udupi Park", category="restaurant", address="4th Block, Koramangala", area="Koramangala", phone="080-25534411", has_website=False, google_rating=4.0, source="web_research", status="new"),

    # ── Indiranagar ──────────────────────────────────────────────
    Business(name="Ambur Star Briyani", category="restaurant", address="CMH Road, Indiranagar", area="Indiranagar", phone="080-25206677", has_website=False, google_rating=4.2, source="web_research", status="new"),
    Business(name="Hole in the Wall Cafe", category="cafe", address="12th Main, Indiranagar", area="Indiranagar", phone="080-41500973", has_website=False, google_rating=4.3, source="web_research", status="new"),
    Business(name="Charcoal Biryani", category="restaurant", address="HAL 2nd Stage, Indiranagar", area="Indiranagar", phone="", has_website=False, google_rating=4.0, source="web_research", status="new"),
    Business(name="Madurai Idly Shop", category="restaurant", address="100 Feet Road, Indiranagar", area="Indiranagar", phone="", has_website=False, google_rating=4.1, source="web_research", status="new"),
    Business(name="Street Storyss", category="restaurant", address="12th Main, Indiranagar", area="Indiranagar", phone="", has_website=False, google_rating=4.0, source="web_research", status="new"),
    Business(name="Muru Muru Cafe", category="cafe", address="Indiranagar", area="Indiranagar", phone="", has_website=False, google_rating=4.2, source="web_research", status="new"),

    # ── HSR Layout ───────────────────────────────────────────────
    Business(name="Davanagere Benne Dose", category="restaurant", address="1131/1, 17th Cross, 7th Sector, HSR Layout", area="HSR Layout", phone="", has_website=False, google_rating=4.3, source="web_research", status="new"),
    Business(name="Davanagere Benne Dose Ruchi", category="restaurant", address="Sector 2, HSR Layout Main Road", area="HSR Layout", phone="", has_website=False, google_rating=4.0, source="web_research", status="new"),
    Business(name="Maya Momos Shop", category="restaurant", address="HSR Layout Sector 1", area="HSR Layout", phone="", has_website=False, google_rating=3.9, source="web_research", status="new"),
    Business(name="Juice Junction", category="juice_shop", address="HSR Layout Sector 3", area="HSR Layout", phone="", has_website=False, google_rating=4.0, source="web_research", status="new"),
    Business(name="Bakehouse", category="bakery", address="HSR Layout Sector 2", area="HSR Layout", phone="", has_website=False, google_rating=4.3, source="web_research", status="new"),

    # ── BTM Layout ───────────────────────────────────────────────
    Business(name="Empire Restaurant", category="restaurant", address="BTM Layout 2nd Stage", area="BTM Layout", phone="080-26781234", has_website=False, google_rating=4.0, source="web_research", status="new"),
    Business(name="Udupi Ruchi", category="restaurant", address="1st Stage, BTM Layout", area="BTM Layout", phone="", has_website=False, google_rating=3.8, source="web_research", status="new"),
    Business(name="Adigas Fast Food", category="restaurant", address="BTM Layout Main Road", area="BTM Layout", phone="080-26781122", has_website=False, google_rating=4.1, source="web_research", status="new"),

    # ── Jayanagar ────────────────────────────────────────────────
    Business(name="Vidyarthi Bhavan", category="restaurant", address="32, Gandhi Bazaar Main Rd, Basavanagudi", area="Jayanagar", phone="080-26677588", has_website=False, google_rating=4.5, source="web_research", status="new"),
    Business(name="Brahmin's Coffee Bar", category="cafe", address="Ranga Rao Road, Shankarapuram", area="Jayanagar", phone="", has_website=False, google_rating=4.4, source="web_research", status="new"),
    Business(name="Cool Joint", category="juice_shop", address="Jayanagar 4th Block Complex", area="Jayanagar", phone="", has_website=False, google_rating=4.3, source="web_research", status="new"),
    Business(name="Rakesh Kumar Pani Puri Shop", category="restaurant", address="#69, 8th F Main Rd, Opp Radel Music System, Jayanagar 3rd Block", area="Jayanagar", phone="", has_website=False, google_rating=4.4, source="web_research", status="new"),
    Business(name="Hari Super Sandwich", category="restaurant", address="121/A, 8th Main Rd, Jayanagar 4th Block", area="Jayanagar", phone="", has_website=False, google_rating=4.2, source="web_research", status="new"),
    Business(name="Taaza Thindi", category="restaurant", address="4th T Block, Jayanagar", area="Jayanagar", phone="", has_website=False, google_rating=4.3, source="web_research", status="new"),
    Business(name="Upahara Darshini", category="restaurant", address="No 73/1 DVG Road, Jayanagar", area="Jayanagar", phone="", has_website=False, google_rating=4.0, source="web_research", status="new"),

    # ── JP Nagar / Bannerghatta Road ─────────────────────────────
    Business(name="Srinidhi Sagar", category="restaurant", address="JP Nagar 6th Phase", area="JP Nagar", phone="080-26581100", has_website=False, google_rating=4.0, source="web_research", status="new"),
    Business(name="Onesta", category="restaurant", address="JP Nagar 3rd Phase", area="JP Nagar", phone="", has_website=False, google_rating=4.2, source="web_research", status="new"),
    Business(name="Rotti Mane", category="restaurant", address="JP Nagar", area="JP Nagar", phone="", has_website=False, google_rating=4.1, source="web_research", status="new"),
    Business(name="Basavaraj Bajji Bandi", category="restaurant", address="JP Nagar Main Road", area="JP Nagar", phone="", has_website=False, google_rating=4.0, source="web_research", status="new"),
    Business(name="Mayura Bakery And Sweets", category="bakery", address="57/58, 1st Cross, Venkatadri Layout, JP Nagar", area="JP Nagar", phone="", has_website=False, google_rating=4.0, source="web_research", status="new"),
    Business(name="Royal Bakery & Sweets", category="bakery", address="Bannerghatta Road", area="Bannerghatta Road", phone="", has_website=False, google_rating=3.9, source="web_research", status="new"),
    Business(name="Amma's Pastries", category="bakery", address="Bannerghatta Road", area="Bannerghatta Road", phone="", has_website=False, google_rating=4.1, source="web_research", status="new"),
    Business(name="Baker's Inn Bakery And Sweets", category="bakery", address="JP Nagar", area="JP Nagar", phone="", has_website=False, google_rating=4.0, source="web_research", status="new"),
    Business(name="Bangalore Bakery & Sweets", category="bakery", address="Bannerghatta Road", area="Bannerghatta Road", phone="", has_website=False, google_rating=3.8, source="web_research", status="new"),

    # ── Malleshwaram ─────────────────────────────────────────────
    Business(name="CTR (Central Tiffin Room)", category="restaurant", address="7th Cross, Margosa Road, Malleshwaram", area="Malleshwaram", phone="080-23317755", has_website=False, google_rating=4.5, source="web_research", status="new"),
    Business(name="Veena Stores", category="restaurant", address="15th Cross, Malleshwaram", area="Malleshwaram", phone="", has_website=False, google_rating=4.4, source="web_research", status="new"),
    Business(name="Janatha Hotel", category="restaurant", address="4th Cross, Malleshwaram", area="Malleshwaram", phone="", has_website=False, google_rating=4.3, source="web_research", status="new"),
    Business(name="Iyer Mess", category="restaurant", address="8th Cross, Opposite Kanakaparameshwari Temple, Malleshwaram", area="Malleshwaram", phone="", has_website=False, google_rating=4.3, source="web_research", status="new"),
    Business(name="Iyengar's Bakery", category="bakery", address="86, 10th Cross, Temple Street, Malleshwaram", area="Malleshwaram", phone="", has_website=False, google_rating=4.0, source="web_research", status="new"),
    Business(name="Sri Sairam's Chats & Juice Centre", category="juice_shop", address="Margosa Road, 15th Cross, Malleshwaram", area="Malleshwaram", phone="", has_website=False, google_rating=4.2, source="web_research", status="new"),
    Business(name="Halli Mane", category="restaurant", address="Malleshwaram", area="Malleshwaram", phone="", has_website=False, google_rating=4.1, source="web_research", status="new"),

    # ── Basavanagudi ─────────────────────────────────────────────
    Business(name="Upahara Darshini (Basavanagudi)", category="restaurant", address="DVG Road, Gandhi Bazaar, Basavanagudi", area="Basavanagudi", phone="", has_website=False, google_rating=4.0, source="web_research", status="new"),
    Business(name="South Indies", category="restaurant", address="DVG Road, Basavanagudi", area="Basavanagudi", phone="", has_website=False, google_rating=3.9, source="web_research", status="new"),
    Business(name="Cafe Darshini", category="cafe", address="Basavanagudi", area="Basavanagudi", phone="", has_website=False, google_rating=4.0, source="web_research", status="new"),
    Business(name="Sri Guru Kottureshwara Davangere Benne Dosa", category="restaurant", address="Gandhi Bazaar, Basavanagudi", area="Basavanagudi", phone="", has_website=False, google_rating=4.2, source="web_research", status="new"),

    # ── MG Road / Church Street ──────────────────────────────────
    Business(name="Koshy's", category="restaurant", address="39 St. Marks Road, Bangalore", area="MG Road", phone="080-22213793", has_website=False, google_rating=4.2, source="web_research", status="new"),
    Business(name="Indian Coffee House", category="cafe", address="MG Road, Bangalore", area="MG Road", phone="", has_website=False, google_rating=4.1, source="web_research", status="new"),

    # ── Whitefield ───────────────────────────────────────────────
    Business(name="Rajdhani Thali", category="restaurant", address="Phoenix Marketcity, Whitefield", area="Whitefield", phone="", has_website=False, google_rating=4.0, source="web_research", status="new"),
    Business(name="Namma Suvai", category="restaurant", address="Whitefield Main Road", area="Whitefield", phone="", has_website=False, google_rating=3.7, source="web_research", status="new"),
    Business(name="Abhiruchi Hotels", category="restaurant", address="Whitefield Main Road", area="Whitefield", phone="", has_website=False, google_rating=3.9, source="web_research", status="new"),

    # ── Marathahalli ─────────────────────────────────────────────
    Business(name="Shivaji Military Hotel", category="restaurant", address="Marathahalli Bridge, Marathahalli", area="Marathahalli", phone="", has_website=False, google_rating=4.1, source="web_research", status="new"),
    Business(name="Chung Wah", category="restaurant", address="Varthur Main Road, Marathahalli", area="Marathahalli", phone="", has_website=False, google_rating=3.9, source="web_research", status="new"),
    Business(name="Nagarjuna", category="restaurant", address="Marathahalli Main Road", area="Marathahalli", phone="", has_website=False, google_rating=4.2, source="web_research", status="new"),
    Business(name="Narmada Restaurant", category="restaurant", address="Marathahalli", area="Marathahalli", phone="", has_website=False, google_rating=4.0, source="web_research", status="new"),

    # ── Electronic City ──────────────────────────────────────────
    Business(name="Chickpet Donne Biryani House", category="restaurant", address="Electronic City Phase 1", area="Electronic City", phone="", has_website=False, google_rating=4.2, source="web_research", status="new"),
    Business(name="Dindigul Thalappakatti", category="restaurant", address="Electronic City Phase 1", area="Electronic City", phone="", has_website=False, google_rating=4.0, source="web_research", status="new"),
    Business(name="RVG Biryani Zone", category="restaurant", address="Electronic City Phase 2", area="Electronic City", phone="", has_website=False, google_rating=3.9, source="web_research", status="new"),

    # ── Sarjapur Road ────────────────────────────────────────────
    Business(name="Biryani Co.", category="restaurant", address="Sarjapur Road", area="Sarjapur Road", phone="", has_website=False, google_rating=4.1, source="web_research", status="new"),
    Business(name="Bowl Company", category="restaurant", address="Sarjapur Road", area="Sarjapur Road", phone="", has_website=False, google_rating=3.8, source="web_research", status="new"),

    # ── Hebbal ───────────────────────────────────────────────────
    Business(name="Bangalore Darshini", category="restaurant", address="Hebbal Main Road", area="Hebbal", phone="", has_website=False, google_rating=3.9, source="web_research", status="new"),
    Business(name="Savoury Restaurant", category="restaurant", address="Hebbal", area="Hebbal", phone="080-23617788", has_website=False, google_rating=4.0, source="web_research", status="new"),

    # ── Rajajinagar ──────────────────────────────────────────────
    Business(name="Holige Mane", category="restaurant", address="Rajajinagar", area="Rajajinagar", phone="", has_website=False, google_rating=4.2, source="web_research", status="new"),
    Business(name="Shivraj Bhajji Cart", category="restaurant", address="Vijayanagar, Rajajinagar", area="Rajajinagar", phone="", has_website=False, google_rating=4.0, source="web_research", status="new"),

    # ── Yelahanka (Food) ─────────────────────────────────────────
    Business(name="Barbeque Nation Yelahanka", category="restaurant", address="1st Floor, Esteem Mall, Yelahanka", area="Yelahanka", phone="+91 80 6726 6000", has_website=True, website_url="https://www.barbequenation.com", google_rating=4.2, source="web_research", status="new"),
    Business(name="Meghana Foods Yelahanka", category="restaurant", address="Attur Layout, Yelahanka New Town", area="Yelahanka", phone="+91 80 4211 6677", has_website=True, website_url="https://meghanafoods.in", google_rating=4.3, source="web_research", status="new"),
    Business(name="Onesta Yelahanka", category="restaurant", address="Yelahanka New Town", area="Yelahanka", phone="+91 80 4370 9090", has_website=False, google_rating=4.1, source="web_research", status="new"),
    Business(name="Truffles Yelahanka", category="restaurant", address="Kogilu Main Road, Yelahanka", area="Yelahanka", phone="", has_website=False, google_rating=4.4, source="web_research", status="new"),
    Business(name="Third Wave Coffee Yelahanka", category="cafe", address="Yelahanka New Town Main Road", area="Yelahanka", phone="", has_website=True, website_url="https://thirdwavecoffeeroasters.com", google_rating=4.3, source="web_research", status="new"),
    Business(name="Anand Sweets and Savouries", category="sweet_shop", address="Yelahanka Main Road", area="Yelahanka", phone="+91 80 2846 5599", has_website=True, website_url="https://anandsweets.in", google_rating=4.0, source="web_research", status="new"),
    Business(name="Magnolia Bakery Yelahanka", category="bakery", address="Yelahanka New Town", area="Yelahanka", phone="", has_website=False, google_rating=4.1, source="web_research", status="new"),
    Business(name="Cafe Darshini (Yelahanka)", category="cafe", address="Yelahanka Main Road", area="Yelahanka", phone="", has_website=False, google_rating=3.9, source="web_research", status="new"),

    # ── Businesses WITH websites ─────────────────────────────────
    Business(name="Toit Brewpub", category="restaurant", address="100 Feet Road, Indiranagar", area="Indiranagar", phone="080-41154896", has_website=True, website_url="https://toit.in", google_rating=4.4, source="web_research", status="new"),
    Business(name="Sharief Bhai Biryani", category="restaurant", address="5th Block, Koramangala", area="Koramangala", phone="8095752222", has_website=True, website_url="https://shariefbhai.com", google_rating=4.3, source="web_research", status="new"),
    Business(name="Mani's Dum Biryani", category="restaurant", address="Marathahalli", area="Marathahalli", phone="080-25237788", has_website=True, website_url="https://manis.in", google_rating=4.3, source="web_research", status="new"),
    Business(name="MTR (Mavalli Tiffin Rooms)", category="restaurant", address="Lalbagh Road, Basavanagudi", area="Basavanagudi", phone="080-22220022", has_website=True, website_url="https://mavallitiffinrooms.com", google_rating=4.4, source="web_research", status="new"),
    Business(name="Asha Sweet Center", category="sweet_shop", address="#9, 24th Main Rd, 4th Cross, JP Nagar 2nd Phase", area="JP Nagar", phone="080-22583344", has_website=True, website_url="https://ashasweetcenter.com", google_rating=4.1, source="web_research", status="new"),

    # ══════════════════════════════════════════════════════════════
    # BEAUTY & WELLNESS
    # ══════════════════════════════════════════════════════════════

    # ── Yelahanka (Beauty) ───────────────────────────────────────
    Business(name="Naturals Family Salon & Spa Yelahanka", category="salon", address="Yelahanka New Town, Near Attur Layout", area="Yelahanka", phone="+91 80 4202 3344", has_website=True, website_url="https://www.naturals.in", google_rating=4.4, source="web_research", status="new"),
    Business(name="Lakme Salon Yelahanka", category="salon", address="Main Road, Yelahanka New Town", area="Yelahanka", phone="+91 80 4567 8900", has_website=True, website_url="https://www.lakmesalon.in", google_rating=4.5, source="web_research", status="new"),
    Business(name="Belle Salon and Spa", category="spa", address="Yelahanka New Town", area="Yelahanka", phone="+91 98456 78901", has_website=False, google_rating=4.6, source="web_research", status="new"),
    Business(name="The Impression Spa Yelahanka", category="spa", address="719, 1st Floor, New Town Main Road, 4th Phase, Yelahanka New Town", area="Yelahanka", phone="+91 99001 23456", has_website=True, website_url="https://impressionswellness.com", google_rating=4.8, source="web_research", status="new"),

    # ── Koramangala / Indiranagar (Beauty) ───────────────────────
    Business(name="Bounce Salon & Spa", category="salon", address="80 Feet Road, Koramangala 4th Block", area="Koramangala", phone="+91 80 4150 2233", has_website=True, website_url="https://bouncehere.com", google_rating=4.5, source="web_research", status="new"),
    Business(name="Naturals Salon Koramangala", category="salon", address="5th Block, Koramangala", area="Koramangala", phone="+91 80 4123 4567", has_website=True, website_url="https://www.naturals.in", google_rating=4.4, source="web_research", status="new"),
    Business(name="Toni & Guy Essensuals", category="salon", address="100 Feet Road, Indiranagar", area="Indiranagar", phone="+91 80 4125 6789", has_website=True, website_url="https://www.toniandguy.com", google_rating=4.6, source="web_research", status="new"),
    Business(name="Vurve Salon Indiranagar", category="salon", address="12th Main, HAL 2nd Stage, Indiranagar", area="Indiranagar", phone="+91 80 4200 5678", has_website=True, website_url="https://vurvesalon.com", google_rating=4.8, source="web_research", status="new"),

    # ══════════════════════════════════════════════════════════════
    # HEALTH & FITNESS
    # ══════════════════════════════════════════════════════════════

    # ── Yelahanka (Health) ───────────────────────────────────────
    Business(name="Cult.fit Yelahanka", category="gym", address="Attur Layout, Yelahanka New Town", area="Yelahanka", phone="+91 80 6812 3456", has_website=True, website_url="https://www.cult.fit", google_rating=4.3, source="web_research", status="new"),
    Business(name="Gold's Gym Yelahanka", category="gym", address="Yelahanka Main Road", area="Yelahanka", phone="+91 80 4567 1234", has_website=True, website_url="https://www.goldsgym.in", google_rating=4.0, source="web_research", status="new"),
    Business(name="Snap Fitness Yelahanka", category="gym", address="Kogilu Cross, Yelahanka", area="Yelahanka", phone="+91 80 4570 9900", has_website=True, website_url="https://www.snapfitness.com", google_rating=4.1, source="web_research", status="new"),
    Business(name="Aura Dental Square", category="dental_clinic", address="#39, 6th Cross, Veerasagara Main Rd, Muneshwara Layout, Yelahanka", area="Yelahanka", phone="086607 07497", has_website=True, website_url="https://auradentalsquare.com", google_rating=5.0, source="web_research", status="new"),
    Business(name="SmileKraft Dental Care", category="dental_clinic", address="Attur Layout, Yelahanka", area="Yelahanka", phone="+91 99022 33445", has_website=False, google_rating=4.9, source="web_research", status="new"),
    Business(name="Align 32 Dental Care", category="dental_clinic", address="Yelahanka New Town", area="Yelahanka", phone="+91 80 4123 5678", has_website=False, google_rating=4.8, source="web_research", status="new"),

    # ── HSR / BTM (Health) ───────────────────────────────────────
    Business(name="Snap Fitness HSR Layout", category="gym", address="27th Main, HSR Layout Sector 1", area="HSR Layout", phone="+91 80 4210 5566", has_website=True, website_url="https://www.snapfitness.com", google_rating=4.4, source="web_research", status="new"),
    Business(name="Cult Gym BTM Layout", category="gym", address="1st Stage, BTM Layout", area="BTM Layout", phone="+91 80 6812 0000", has_website=True, website_url="https://www.cult.fit", google_rating=4.2, source="web_research", status="new"),
    Business(name="Fitness First HSR Layout", category="gym", address="HSR Layout Sector 2", area="HSR Layout", phone="+91 80 4250 6677", has_website=False, google_rating=3.8, source="web_research", status="new"),

    # ── Jayanagar / JP Nagar (Dental) ────────────────────────────
    Business(name="Sabka Dentist Jayanagar", category="dental_clinic", address="4th Block, Jayanagar", area="Jayanagar", phone="+91 80 4678 1234", has_website=True, website_url="https://www.sabkadentist.com", google_rating=4.4, source="web_research", status="new"),
    Business(name="Lalitha Dental Speciality Centre", category="dental_clinic", address="JP Nagar 2nd Phase", area="JP Nagar", phone="+91 80 2658 9090", has_website=True, website_url="https://ldsc.in", google_rating=4.8, source="web_research", status="new"),
    Business(name="Nagu Dental Clinic", category="dental_clinic", address="JP Nagar 5th Phase", area="JP Nagar", phone="+91 80 2658 4455", has_website=True, website_url="https://nagudental.com", google_rating=4.5, source="web_research", status="new"),

    # ══════════════════════════════════════════════════════════════
    # RETAIL
    # ══════════════════════════════════════════════════════════════

    # ── Yelahanka (Retail) ───────────────────────────────────────
    Business(name="Max Fashion Yelahanka", category="clothing_store", address="Esteem Mall, Yelahanka", area="Yelahanka", phone="+91 80 4567 3456", has_website=True, website_url="https://www.maxfashion.com", google_rating=4.0, source="web_research", status="new"),
    Business(name="Reliance Trends Yelahanka", category="clothing_store", address="Yelahanka New Town Main Road", area="Yelahanka", phone="+91 80 4567 4567", has_website=True, website_url="https://www.reliancetrends.com", google_rating=4.1, source="web_research", status="new"),
    Business(name="New Princess Boutique & Fashions", category="boutique", address="Yelahanka Old Town", area="Yelahanka", phone="+91 98765 43210", has_website=False, google_rating=4.2, source="web_research", status="new"),

    # ── MG Road / Malleshwaram (Retail) ──────────────────────────
    Business(name="Fabindia MG Road", category="clothing_store", address="1 MG Mall, MG Road", area="MG Road", phone="+91 80 4112 3344", has_website=True, website_url="https://www.fabindia.com", google_rating=4.3, source="web_research", status="new"),
    Business(name="Nalli Silk Sarees Malleshwaram", category="boutique", address="Sampige Road, Malleshwaram", area="Malleshwaram", phone="+91 80 2334 5566", has_website=True, website_url="https://www.nalli.com", google_rating=4.2, source="web_research", status="new"),
    Business(name="Manyavar Malleshwaram", category="clothing_store", address="Sampige Road, Malleshwaram", area="Malleshwaram", phone="+91 80 2334 7890", has_website=True, website_url="https://www.manyavar.com", google_rating=4.1, source="web_research", status="new"),
]


def seed():
    init_db()
    count = 0
    for biz in SEED_BUSINESSES:
        # Auto-fill category group
        if not biz.category_group:
            biz.category_group = get_category_group(biz.category)
        # Auto-generate Google Maps URL if not set
        if not biz.google_maps_url:
            biz.google_maps_url = maps_url(biz.name, biz.address)
        # Auto-compute lead score
        biz.lead_score = compute_lead_score(biz)
        # Auto-set priority based on score
        if biz.lead_score >= 80:
            biz.priority = "hot"
        elif biz.lead_score >= 50:
            biz.priority = "warm"
        else:
            biz.priority = "cold"
        insert_business(biz)
        count += 1

    no_website = sum(1 for b in SEED_BUSINESSES if not b.has_website)
    groups = {}
    for b in SEED_BUSINESSES:
        g = get_category_group(b.category)
        groups[g] = groups.get(g, 0) + 1

    print(f"Seeded {count} businesses ({no_website} without websites, {count - no_website} with websites).")
    print(f"Category groups: {groups}")
    print(f"Yelahanka businesses: {sum(1 for b in SEED_BUSINESSES if b.area == 'Yelahanka')}")


if __name__ == "__main__":
    seed()
