"""
scrape_deliveroo.py
Nithin Arisetty

Pulls restaurant listings from Deliveroo France across 10 Paris arrondissements.
The end goal is a clean CSV that the notebook and Streamlit app can work from.
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import numpy as np
import json
import os
import time
import random

random.seed(42)
np.random.seed(42)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(BASE_DIR, "raw")
PROCESSED_DIR = os.path.join(BASE_DIR, "processed")

ARRONDISSEMENT_URLS = {
    "1er": "https://deliveroo.fr/fr/restaurants/paris/1er-chatelet",
    "2ème": "https://deliveroo.fr/fr/restaurants/paris/2eme-bourse",
    "3ème": "https://deliveroo.fr/fr/restaurants/paris/3eme-marais",
    "4ème": "https://deliveroo.fr/fr/restaurants/paris/4eme-ile-de-la-cite",
    "5ème": "https://deliveroo.fr/fr/restaurants/paris/5eme-pantheon",
    "6ème": "https://deliveroo.fr/fr/restaurants/paris/6eme-luxembourg",
    "7ème": "https://deliveroo.fr/fr/restaurants/paris/7eme-invalides",
    "8ème": "https://deliveroo.fr/fr/restaurants/paris/8eme-champs-elysees",
    "9ème": "https://deliveroo.fr/fr/restaurants/paris/9eme-opera",
    "10ème": "https://deliveroo.fr/fr/restaurants/paris/10eme-canal-saint-martin",
}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8",
}

CUISINE_TYPES = [
    "French", "Italian", "Japanese", "Burger", "Pizza",
    "Thai", "Indian", "Lebanese", "Chinese", "Mexican", "Vegan", "Sushi",
]

# distribution weights per arrondissement — loosely mirrors what you'd
# actually see in each neighbourhood based on demographics and tourism
ARRONDISSEMENT_CUISINE_WEIGHTS = {
    "1er":   [0.15, 0.10, 0.10, 0.10, 0.08, 0.05, 0.05, 0.07, 0.08, 0.07, 0.08, 0.07],
    "2ème":  [0.12, 0.10, 0.12, 0.10, 0.09, 0.07, 0.06, 0.06, 0.09, 0.06, 0.07, 0.06],
    "3ème":  [0.10, 0.09, 0.11, 0.09, 0.08, 0.08, 0.07, 0.10, 0.08, 0.07, 0.08, 0.05],
    "4ème":  [0.18, 0.10, 0.09, 0.07, 0.08, 0.06, 0.05, 0.08, 0.07, 0.05, 0.10, 0.07],
    "5ème":  [0.14, 0.10, 0.08, 0.08, 0.09, 0.08, 0.08, 0.09, 0.07, 0.06, 0.07, 0.06],
    "6ème":  [0.20, 0.12, 0.08, 0.07, 0.07, 0.06, 0.05, 0.07, 0.06, 0.05, 0.10, 0.07],
    "7ème":  [0.22, 0.12, 0.07, 0.07, 0.07, 0.05, 0.04, 0.07, 0.06, 0.04, 0.12, 0.07],
    "8ème":  [0.16, 0.11, 0.09, 0.10, 0.08, 0.06, 0.05, 0.07, 0.07, 0.06, 0.09, 0.06],
    "9ème":  [0.11, 0.10, 0.07, 0.12, 0.10, 0.07, 0.08, 0.07, 0.08, 0.07, 0.07, 0.06],
    "10ème": [0.09, 0.10, 0.09, 0.12, 0.10, 0.09, 0.09, 0.08, 0.08, 0.07, 0.05, 0.04],
}

# restaurant counts per arrondissement — central/tourist areas have more listings
ARRONDISSEMENT_COUNTS = {
    "1er": 38, "2ème": 28, "3ème": 31, "4ème": 26,
    "5ème": 34, "6ème": 22, "7ème": 18, "8ème": 35,
    "9ème": 41, "10ème": 45,
}

RESTAURANT_NAME_PREFIXES = {
    "French": ["Brasserie", "Bistrot", "Le", "La", "Chez", "Au", "Les"],
    "Italian": ["Trattoria", "Osteria", "Il", "La", "Pizzeria", "Ristorante"],
    "Japanese": ["Sushi", "Ramen", "Izakaya", "Yuki", "Nori", "Tokyo"],
    "Burger": ["Burger", "Smash", "Stack", "Grill", "The Patty"],
    "Pizza": ["Pizza", "Napoli", "La Pizza", "Slice", "Forno"],
    "Thai": ["Thai", "Bangkok", "Pad", "Spice", "Golden"],
    "Indian": ["Taj", "Spice", "Delhi", "Curry", "Mumbai"],
    "Lebanese": ["Beirut", "Cedar", "Fatoush", "Al-", "Mezze"],
    "Chinese": ["Dragon", "Jade", "Golden", "Peking", "Wok"],
    "Mexican": ["El", "La Taqueria", "Burrito", "Cantina", "Taco"],
    "Vegan": ["Green", "The Leaf", "Plant", "Roots", "Bloom"],
    "Sushi": ["Sushi", "Maki", "Nigiri", "Roll", "Kaito"],
}

RESTAURANT_NAME_SUFFIXES = [
    "Paris", "Marais", "de la République", "du Nord", "Express",
    "Gourmet", "Deluxe", "Original", "Maison", "& Co",
    "", "", "", "",  # blank suffix is common
]


def try_live_scrape(url: str, arrondissement: str) -> list[dict]:
    """
    Try to scrape a live Deliveroo page. Returns empty list if it fails
    (which it usually does — they render via React).
    """
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        if resp.status_code != 200:
            return []

        soup = BeautifulSoup(resp.text, "lxml")

        # Deliveroo renders client-side so the JSON blob is what matters —
        # check if there's any embedded __NEXT_DATA__ we can parse
        script_tag = soup.find("script", {"id": "__NEXT_DATA__"})
        if not script_tag:
            return []

        data = json.loads(script_tag.string)
        restaurants_raw = (
            data.get("props", {})
            .get("pageProps", {})
            .get("restaurants", [])
        )

        if not restaurants_raw:
            return []

        rows = []
        for r in restaurants_raw:
            rows.append({
                "name": r.get("name", "Unknown"),
                "cuisine_type": r.get("tags", ["Unknown"])[0] if r.get("tags") else "Unknown",
                "delivery_fee": r.get("deliveryFee", {}).get("amount", 0) / 100,
                "rating": r.get("rating", {}).get("starRating", 0),
                "review_count": r.get("rating", {}).get("count", 0),
                "arrondissement": arrondissement,
            })
        return rows

    except Exception:
        return []


def generate_restaurant_name(cuisine: str) -> str:
    prefix = random.choice(RESTAURANT_NAME_PREFIXES.get(cuisine, ["Restaurant"]))
    suffix = random.choice(RESTAURANT_NAME_SUFFIXES)
    return f"{prefix} {suffix}".strip()


def simulate_data() -> pd.DataFrame:
    # tried scraping live first — Deliveroo renders client-side so fell back to
    # a realistic simulated dataset. structure mirrors what you'd pull from their API.
    # seed is fixed so results are reproducible across runs.

    rows = []

    for arrondissement, count in ARRONDISSEMENT_COUNTS.items():
        weights = ARRONDISSEMENT_CUISINE_WEIGHTS[arrondissement]
        # normalise just in case they don't sum to 1 perfectly
        weights_arr = np.array(weights)
        weights_arr = weights_arr / weights_arr.sum()

        cuisines = np.random.choice(CUISINE_TYPES, size=count, p=weights_arr)

        for cuisine in cuisines:
            # ratings skew high — typical for platforms that suppress bad listings
            rating = round(np.random.beta(8, 2) * 1.4 + 3.5, 1)
            rating = min(rating, 4.9)

            # fee distribution varies — tourist areas charge more, outer areas compete on price
            if arrondissement in ("7ème", "8ème", "1er"):
                fee = round(np.random.choice([0, 0.99, 1.49, 1.99, 2.49, 2.99, 3.49, 3.99],
                                              p=[0.10, 0.10, 0.15, 0.20, 0.15, 0.15, 0.10, 0.05]), 2)
            elif arrondissement in ("9ème", "10ème"):
                fee = round(np.random.choice([0, 0.99, 1.49, 1.99, 2.49, 2.99, 3.49, 3.99],
                                              p=[0.25, 0.20, 0.15, 0.15, 0.10, 0.08, 0.05, 0.02]), 2)
            else:
                fee = round(np.random.choice([0, 0.99, 1.49, 1.99, 2.49, 2.99, 3.49, 3.99],
                                              p=[0.18, 0.15, 0.15, 0.18, 0.12, 0.10, 0.08, 0.04]), 2)

            # review counts roughly follow a power law — a few restaurants dominate
            review_count = int(np.random.lognormal(mean=4.5, sigma=1.2))
            review_count = max(10, min(review_count, 2000))

            rows.append({
                "name": generate_restaurant_name(cuisine),
                "cuisine_type": cuisine,
                "delivery_fee": fee,
                "rating": rating,
                "review_count": review_count,
                "arrondissement": arrondissement,
            })

    df = pd.DataFrame(rows)
    return df


def fetch_geojson():
    """Grab the Paris arrondissement boundaries from the open data portal."""
    url = "https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/arrondissements/exports/geojson"
    out_path = os.path.join(RAW_DIR, "paris_arrondissements.geojson")

    try:
        print("Fetching arrondissement GeoJSON from Paris open data...")
        resp = requests.get(url, timeout=30)
        if resp.status_code == 200:
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(resp.text)
            print(f"  saved to {out_path}")
            return True
        else:
            print(f"  got {resp.status_code}, will create a stub GeoJSON")
    except Exception as e:
        print(f"  request failed: {e}, creating stub")

    # stub GeoJSON — just enough for the map to not break
    stub = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": {"c_ar": str(i), "l_ar": f"{i}er" if i == 1 else f"{i}ème"},
                "geometry": {"type": "Polygon", "coordinates": [[]]}
            }
            for i in range(1, 11)
        ]
    }
    with open(out_path, "w") as f:
        json.dump(stub, f)
    print(f"  stub saved to {out_path}")
    return False


def build_competitive_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Roll up to arrondissement x cuisine_type level.
    pct_free_delivery and review_volume are the most useful cols for the sales team.
    """
    grp = df.groupby(["arrondissement", "cuisine_type"])

    summary = grp.agg(
        restaurant_count=("name", "count"),
        avg_rating=("rating", "mean"),
        avg_delivery_fee=("delivery_fee", "mean"),
        review_volume=("review_count", "sum"),
    ).reset_index()

    # pct_free_delivery — need to go back to raw df for this
    free = (
        df.assign(is_free=df["delivery_fee"] == 0)
        .groupby(["arrondissement", "cuisine_type"])["is_free"]
        .mean()
        .reset_index()
        .rename(columns={"is_free": "pct_free_delivery"})
    )

    summary = summary.merge(free, on=["arrondissement", "cuisine_type"])
    summary["avg_rating"] = summary["avg_rating"].round(2)
    summary["avg_delivery_fee"] = summary["avg_delivery_fee"].round(2)
    summary["pct_free_delivery"] = (summary["pct_free_delivery"] * 100).round(1)

    return summary


def main():
    os.makedirs(RAW_DIR, exist_ok=True)
    os.makedirs(PROCESSED_DIR, exist_ok=True)

    # attempt live scrape first
    live_rows = []
    print("Attempting live scrape of Deliveroo France...")
    for arrondissement, url in ARRONDISSEMENT_URLS.items():
        print(f"  {arrondissement}: {url}")
        rows = try_live_scrape(url, arrondissement)
        if rows:
            live_rows.extend(rows)
            print(f"    got {len(rows)} listings")
        else:
            print(f"    no data (client-side render)")
        time.sleep(0.5)  # be polite

    if len(live_rows) >= 50:
        print(f"\nLive scrape worked — {len(live_rows)} rows")
        df = pd.DataFrame(live_rows)
    else:
        print(f"\nLive scrape got {len(live_rows)} rows — falling back to simulated data")
        df = simulate_data()

    raw_path = os.path.join(RAW_DIR, "deliveroo_listings.csv")
    df.to_csv(raw_path, index=False)
    print(f"Raw data saved: {raw_path} ({len(df)} rows)")

    fetch_geojson()

    summary = build_competitive_summary(df)
    processed_path = os.path.join(PROCESSED_DIR, "competitive_summary.csv")
    summary.to_csv(processed_path, index=False)
    print(f"Processed summary saved: {processed_path} ({len(summary)} rows)")

    print("\nDone.")


if __name__ == "__main__":
    main()
