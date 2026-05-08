# Deployment Guide — Streamlit Cloud

## Steps to deploy

1. **Push repo to GitHub** (already done — see README for repo URL)

2. **Go to [share.streamlit.io](https://share.streamlit.io)**
   - Sign in with your GitHub account

3. **Connect the GitHub repo**
   - Click "New app"
   - Select the `paris-food-delivery-intel` repository
   - Branch: `main`

4. **Set main file path**
   ```
   app/streamlit_app.py
   ```

5. **No secrets required**
   - This project only uses public data and local files
   - No API keys, no environment variables

6. **Deploy**
   - Click Deploy
   - Streamlit Cloud will install dependencies from `requirements.txt` automatically
   - Build typically takes 2–3 minutes

7. **Copy the live URL into README.md**
   - Format: `https://<your-app-name>.streamlit.app`
   - Update the "Live demo" section in README.md

## Notes

- The app loads data from `data/raw/` and `data/processed/` relative to the project root
- If deploying to a different platform (Render, Railway, etc.), set the working directory to the repo root
- The GeoJSON for the Paris arrondissement map is fetched from Paris Open Data at scrape time — if the request fails, the scraper saves a stub and the map falls back to circle markers
- `streamlit-folium` can be slow on first render for the choropleth — this is expected
