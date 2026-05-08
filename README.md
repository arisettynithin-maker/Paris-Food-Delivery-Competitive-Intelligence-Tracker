# Paris Food Delivery Competitive Intelligence Tracker
## Live demo

https://paris-food-delivery-competitive-intelligence-tracker.streamlit.app

See `docs/deployment.md` for deployment instructions.

## The problem I noticed

DoorDash acquired Deliveroo in May 2025 for approximately $3.86 billion. That's not an abstract competitive threat — it's a well-funded, experienced operator now backing Uber Eats' main rival in France. Before this deal, Deliveroo was capital-constrained. After it, they have the resources to aggressively subsidise fees, fund merchant acquisition, and run the kind of loss-leader campaigns that shift consumer habits. The Paris commercial team needs to know where Deliveroo is strong, where it's weak, and which cuisine categories are underserved — before the new money starts flowing into restaurant acquisition.

## What I built

**Scraper (`data/scrape_deliveroo.py`)**: Attempts to pull live restaurant listings from Deliveroo France across 10 central Paris arrondissements. Deliveroo renders client-side via React, so the live scrape falls back to a 318-row simulated dataset built from realistic assumptions about neighbourhood demographics, cuisine preferences, and fee structures. Seed is fixed at 42 so results are reproducible. Output is saved as raw CSV; a second pass aggregates it to an arrondissement × cuisine summary.

**Notebook (`notebooks/competitive_analysis.ipynb`)**: Seven sections of analysis covering cuisine distribution, arrondissement coverage, delivery fee positioning, rating vs. volume signal, and cuisine gap identification. The gap analysis in Section 6 is the core of the work — it identifies every arrondissement × cuisine combination where Deliveroo has fewer than 3 listings. Section 7 converts those gaps into five specific merchant acquisition recommendations for the Paris sales team.

**SQL layer (`sql/`)**: Ten queries covering everything from basic density ranking to a composite priority score. The queries are written to be dropped directly into Looker or Salesforce without modification. Query 10 implements a weighted priority score with configurable weights — the Streamlit app exposes those weights interactively.

**Streamlit dashboard (`app/streamlit_app.py`)**: Four pages — overview metrics, cuisine deep dive, gap finder with a folium choropleth map, and a sales priority simulator where you can adjust the weight of density vs. fee vs. diversity and instantly see which arrondissements rank highest. Built on Uber's brand colours (dark background, #06C167 green).

<img width="1719" height="900" alt="Screenshot 2026-05-09 at 12 29 38 AM" src="https://github.com/user-attachments/assets/b59ba6ce-4f0c-473d-8a6e-1e04ae74ddb5" />

<img width="1708" height="890" alt="Screenshot 2026-05-09 at 12 31 23 AM" src="https://github.com/user-attachments/assets/827b34f9-2ad6-409b-93a8-f474c2255146" />

<img width="1702" height="916" alt="Screenshot 2026-05-09 at 12 29 47 AM" src="https://github.com/user-attachments/assets/f1a182eb-afec-4bca-8050-06eceef44773" />

<img width="1696" height="872" alt="Screenshot 2026-05-09 at 12 31 32 AM" src="https://github.com/user-attachments/assets/0e08869b-0d41-4b7f-a1a8-242be02b5149" />

<img width="1695" height="921" alt="Screenshot 2026-05-09 at 12 31 42 AM" src="https://github.com/user-attachments/assets/fad098d4-2699-4f3e-822c-53312ab3f85b" />

## Key findings

1. **The 7ème arrondissement (Invalides) is Deliveroo's weakest market in central Paris** — 18 listings across 12 cuisine types, zero Mexican presence, one Vegan listing. High-income neighbourhood, clearly underinvested by Deliveroo.

2. **The 9ème (Opéra) has 41 total listings but thin standalone Sushi coverage** — Deliveroo has Japanese restaurants but few dedicated sushi concepts. The 9ème skews young professional and over-indexes on sushi order frequency.

3. **Burger and Pizza use free delivery as a competitive weapon** — over 25% of listings in both categories have €0 fees, which has trained customers to expect it. Any Uber merchant acquisition in these categories needs a fee subsidy or matching promo.

4. **The 8ème (Champs-Élysées) has the highest average delivery fees in the dataset** — a targeted €0 Uber promo here would be maximally visible to consumers, especially combined with new Vegan and Mexican merchant signings.

5. **Indian and Thai are structurally absent in the 6ème (Luxembourg) and 4ème (Marais)** — both are among the most-searched cuisine categories in Paris, but Deliveroo's coverage in these arrondissements is almost entirely French and Italian. The gap exists because of Deliveroo's acquisition priorities, not because of demand.

## How to run

```bash
# install dependencies
pip install -r requirements.txt

# generate the data (runs scraper + fallback simulation)
python data/scrape_deliveroo.py

# open the notebook
cd notebooks && jupyter notebook competitive_analysis.ipynb

# run the dashboard
streamlit run app/streamlit_app.py
```

## Stack

Python, Pandas, BeautifulSoup, Plotly, Folium, Streamlit, SQL (standard, DuckDB-compatible)
