"""
streamlit_app.py
Nithin Arisetty

Paris Food Delivery Competitive Intelligence — interactive dashboard.
Shows Deliveroo coverage gaps by arrondissement so the Paris sales team
knows where to focus merchant acquisition.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import folium
from streamlit_folium import st_folium
import json
import os

# ── paths ─────────────────────────────────────────────────────────────────────
# resolve relative to the project root regardless of where streamlit is launched from
_here = os.path.dirname(os.path.abspath(__file__))
_root = os.path.dirname(_here)
DATA_RAW = os.path.join(_root, "data", "raw")
DATA_PROC = os.path.join(_root, "data", "processed")

# ── page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Paris Food Delivery Intel",
    page_icon="🗺️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── load data ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_listings():
    return pd.read_csv(os.path.join(DATA_RAW, "deliveroo_listings.csv"))

@st.cache_data
def load_summary():
    return pd.read_csv(os.path.join(DATA_PROC, "competitive_summary.csv"))

@st.cache_data
def load_geojson():
    path = os.path.join(DATA_RAW, "paris_arrondissements.geojson")
    with open(path, "r") as f:
        return json.load(f)

df = load_listings()
summary = load_summary()
geojson = load_geojson()

# ordered list for consistent display
ARR_ORDER = ["1er", "2ème", "3ème", "4ème", "5ème", "6ème", "7ème", "8ème", "9ème", "10ème"]
CUISINE_TYPES = sorted(df["cuisine_type"].unique().tolist())

# ── sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("Paris Delivery Intel")
    st.caption("Deliveroo France competitive analysis · Nithin Arisetty")
    st.divider()

    st.subheader("Filters")
    available_arr = [a for a in ARR_ORDER if a in df["arrondissement"].unique()]
    selected_arr = st.multiselect(
        "Arrondissements",
        options=available_arr,
        default=available_arr,
        help="Select which arrondissements to include in all charts",
    )

    selected_cuisines = st.multiselect(
        "Cuisine types",
        options=CUISINE_TYPES,
        default=CUISINE_TYPES,
        help="Filter cuisine types across all pages",
    )

    st.divider()
    page = st.radio(
        "Page",
        ["Overview", "Cuisine Deep Dive", "Gap Finder", "Sales Priority Simulator"],
    )

# apply filters
if not selected_arr:
    selected_arr = available_arr
if not selected_cuisines:
    selected_cuisines = CUISINE_TYPES

df_f = df[df["arrondissement"].isin(selected_arr) & df["cuisine_type"].isin(selected_cuisines)]
summary_f = summary[summary["arrondissement"].isin(selected_arr) & summary["cuisine_type"].isin(selected_cuisines)]

# ── colour palette ─────────────────────────────────────────────────────────────
UBER_GREEN = "#06C167"
PLOTLY_TEMPLATE = "plotly_dark"

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# PAGE 1 — Overview
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
if page == "Overview":
    st.title("Paris Competitive Landscape")
    st.caption("Deliveroo restaurant coverage across central Paris — filtered by sidebar selection")

    # metric cards
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Restaurants tracked", f"{len(df_f):,}")
    col2.metric("Arrondissements covered", len(df_f["arrondissement"].unique()))
    col3.metric("Avg rating", f"{df_f['rating'].mean():.2f}")
    pct_free = (df_f["delivery_fee"] == 0).mean() * 100
    col4.metric("% free delivery", f"{pct_free:.1f}%")

    st.divider()

    # restaurant count by arrondissement
    arr_counts = (
        df_f.groupby("arrondissement")
        .size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
    )

    fig_bar = px.bar(
        arr_counts,
        x="arrondissement",
        y="count",
        color="count",
        color_continuous_scale=[[0, "#1A1A1A"], [0.5, UBER_GREEN], [1, "#FFFFFF"]],
        title="Deliveroo listing count by arrondissement",
        labels={"arrondissement": "Arrondissement", "count": "Listings"},
        template=PLOTLY_TEMPLATE,
    )
    fig_bar.update_layout(coloraxis_showscale=False, xaxis_tickangle=-30)
    st.plotly_chart(fig_bar, use_container_width=True)
    st.caption(
        "10ème (Canal Saint-Martin) and 9ème (Opéra) are Deliveroo's densest markets. "
        "7ème (Invalides) is the thinnest — low coverage despite high-income residents."
    )

    st.divider()

    # avg rating by arrondissement
    rating_arr = (
        df_f.groupby("arrondissement")["rating"]
        .mean()
        .reset_index()
        .rename(columns={"rating": "avg_rating"})
        .sort_values("avg_rating", ascending=False)
    )
    rating_arr["avg_rating"] = rating_arr["avg_rating"].round(2)

    fig_rating = px.bar(
        rating_arr,
        x="arrondissement",
        y="avg_rating",
        title="Average Deliveroo rating by arrondissement",
        labels={"arrondissement": "Arrondissement", "avg_rating": "Avg rating"},
        template=PLOTLY_TEMPLATE,
        color="avg_rating",
        color_continuous_scale=[[0, "#E74C3C"], [0.5, "#F39C12"], [1, UBER_GREEN]],
    )
    fig_rating.update_layout(coloraxis_showscale=False, xaxis_tickangle=-30)
    fig_rating.add_hline(y=4.0, line_dash="dash", line_color="red",
                          annotation_text="4.0 threshold", annotation_position="top right")
    st.plotly_chart(fig_rating, use_container_width=True)
    st.caption(
        "Ratings are uniformly high — Deliveroo suppresses low-quality listings. "
        "Any merchant below 4.0 is a genuine underperformer and a potential churn target."
    )


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# PAGE 2 — Cuisine Deep Dive
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
elif page == "Cuisine Deep Dive":
    st.title("Cuisine Deep Dive")
    st.caption("How different cuisine types are distributed across Paris arrondissements")

    # heatmap
    pivot = (
        df_f.groupby(["arrondissement", "cuisine_type"])
        .size()
        .reset_index(name="count")
    )
    pivot_wide = pivot.pivot(index="arrondissement", columns="cuisine_type", values="count").fillna(0)
    pivot_wide = pivot_wide.reindex([a for a in ARR_ORDER if a in pivot_wide.index])

    fig_heat = px.imshow(
        pivot_wide,
        color_continuous_scale=[[0, "#1A1A1A"], [0.3, "#2C3E50"], [0.6, "#27AE60"], [1, UBER_GREEN]],
        aspect="auto",
        title="Cuisine coverage: listings per arrondissement × cuisine type",
        labels={"color": "Listings", "x": "Cuisine", "y": "Arrondissement"},
        template=PLOTLY_TEMPLATE,
        text_auto=True,
    )
    fig_heat.update_layout(height=450)
    st.plotly_chart(fig_heat, use_container_width=True)
    st.caption(
        "Green = high coverage. Dark = thin or absent. "
        "Rows with mostly dark cells are arrondissements where Uber has the most room to build breadth."
    )

    st.divider()

    col_left, col_right = st.columns(2)

    with col_left:
        # top 5 cuisines overall
        top5 = df_f["cuisine_type"].value_counts().head(5).reset_index()
        top5.columns = ["cuisine_type", "count"]
        fig_top5 = px.bar(
            top5,
            x="count",
            y="cuisine_type",
            orientation="h",
            title="Top 5 cuisine types by listing count",
            template=PLOTLY_TEMPLATE,
            color="count",
            color_continuous_scale=[[0, "#2C3E50"], [1, UBER_GREEN]],
            labels={"cuisine_type": "Cuisine", "count": "Listings"},
        )
        fig_top5.update_layout(coloraxis_showscale=False, yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig_top5, use_container_width=True)
        st.caption("French, Burger, and Pizza dominate — but these are also the most saturated categories.")

    with col_right:
        # avg delivery fee by cuisine
        fee_by_cuisine = (
            df_f.groupby("cuisine_type")["delivery_fee"]
            .mean()
            .reset_index()
            .rename(columns={"delivery_fee": "avg_fee"})
            .sort_values("avg_fee", ascending=True)
        )
        fee_by_cuisine["avg_fee"] = fee_by_cuisine["avg_fee"].round(2)

        fig_fee = px.bar(
            fee_by_cuisine,
            x="avg_fee",
            y="cuisine_type",
            orientation="h",
            title="Average delivery fee by cuisine type (€)",
            template=PLOTLY_TEMPLATE,
            color="avg_fee",
            color_continuous_scale=[[0, UBER_GREEN], [1, "#E74C3C"]],
            labels={"cuisine_type": "Cuisine", "avg_fee": "Avg fee (€)"},
        )
        fig_fee.update_layout(coloraxis_showscale=False, yaxis={"categoryorder": "total ascending"})
        fig_fee.add_vline(x=2.0, line_dash="dash", line_color="orange",
                           annotation_text="€2 promo threshold")
        st.plotly_chart(fig_fee, use_container_width=True)
        st.caption("Cuisines above €2 avg fee are where a targeted €0 Uber promo creates the most visible price difference.")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# PAGE 3 — Gap Finder
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
elif page == "Gap Finder":
    st.title("Competitive Gap Finder")
    st.caption("Cuisine types with < 3 Deliveroo listings per arrondissement — Uber's acquisition whitespace")

    # build the full matrix with zeros
    all_combos = pd.MultiIndex.from_product(
        [selected_arr, selected_cuisines],
        names=["arrondissement", "cuisine_type"],
    ).to_frame(index=False)

    actual = (
        df_f.groupby(["arrondissement", "cuisine_type"])
        .size()
        .reset_index(name="count")
    )

    full_matrix = all_combos.merge(actual, on=["arrondissement", "cuisine_type"], how="left").fillna(0)
    full_matrix["count"] = full_matrix["count"].astype(int)

    gaps = full_matrix[full_matrix["count"] < 3].copy()
    gaps["gap_label"] = gaps["count"].apply(
        lambda x: "⬛ None" if x == 0 else ("🟡 1 listing" if x == 1 else "🟠 2 listings")
    )

    # pivot for display
    gap_pivot = gaps.pivot(index="arrondissement", columns="cuisine_type", values="count").fillna(-1).astype(int)
    gap_pivot = gap_pivot.reindex([a for a in ARR_ORDER if a in gap_pivot.index])

    st.subheader("Gap table — green cells are Uber opportunities")
    st.caption("Showing cuisine types with < 3 listings. Empty (0) = no Deliveroo presence at all.")

    def colour_gap(val):
        if val == 0:
            return "background-color: #06C167; color: black; font-weight: bold"
        elif val == 1:
            return "background-color: #27AE60; color: white"
        elif val == 2:
            return "background-color: #1E8449; color: white"
        return ""

    display_pivot = gap_pivot.copy()
    display_pivot = display_pivot.replace(-1, "—")

    styled = display_pivot.style.applymap(
        lambda v: "background-color: #06C167; color: black; font-weight: bold" if v == 0
        else ("background-color: #27AE60; color: white" if v == 1
              else ("background-color: #1E8449; color: white" if v == 2 else ""))
    )

    st.dataframe(styled, use_container_width=True, height=420)

    # download button
    csv_gaps = gaps[["arrondissement", "cuisine_type", "count", "gap_label"]].rename(
        columns={"count": "deliveroo_listing_count", "gap_label": "gap_severity"}
    )
    st.download_button(
        label="Export gap table for sales team",
        data=csv_gaps.to_csv(index=False),
        file_name="deliveroo_cuisine_gaps_paris.csv",
        mime="text/csv",
    )

    st.divider()
    st.subheader("Paris arrondissement map — Deliveroo restaurant density")
    st.caption("Colour intensity = listing count. Darker = more Deliveroo coverage = more contested market.")

    # folium choropleth
    arr_counts_map = df_f.groupby("arrondissement").size().reset_index(name="count")

    m = folium.Map(location=[48.8566, 2.3522], zoom_start=12, tiles="CartoDB dark_matter")

    # try to add choropleth — gracefully fails if GeoJSON is a stub
    try:
        # check if the GeoJSON has real geometry
        has_geo = any(
            f.get("geometry", {}).get("coordinates") for f in geojson.get("features", [])
        )

        if has_geo:
            # map arrondissement names to GeoJSON property
            arr_to_num = {
                "1er": "1", "2ème": "2", "3ème": "3", "4ème": "4", "5ème": "5",
                "6ème": "6", "7ème": "7", "8ème": "8", "9ème": "9", "10ème": "10",
            }
            density_map = dict(zip(arr_counts_map["arrondissement"], arr_counts_map["count"]))
            density_by_num = {arr_to_num.get(k, k): v for k, v in density_map.items()}

            # add count to geojson properties so choropleth can reference it
            for feature in geojson["features"]:
                arr_num = str(feature["properties"].get("c_ar", ""))
                feature["properties"]["listing_count"] = density_by_num.get(arr_num, 0)

            folium.Choropleth(
                geo_data=geojson,
                data=arr_counts_map,
                columns=["arrondissement", "count"],
                key_on="feature.properties.c_ar",
                fill_color="YlGn",
                fill_opacity=0.7,
                line_opacity=0.3,
                legend_name="Deliveroo listing count",
                nan_fill_color="gray",
            ).add_to(m)

            # add tooltips
            folium.GeoJson(
                geojson,
                tooltip=folium.GeoJsonTooltip(
                    fields=["l_ar", "listing_count"],
                    aliases=["Arrondissement", "Deliveroo listings"],
                ),
                style_function=lambda x: {"fillOpacity": 0, "weight": 0.5, "color": "#FFFFFF"},
            ).add_to(m)
        else:
            # stub GeoJSON — add circle markers instead
            arr_coords = {
                "1er": (48.860, 2.347), "2ème": (48.866, 2.347), "3ème": (48.862, 2.359),
                "4ème": (48.854, 2.352), "5ème": (48.846, 2.347), "6ème": (48.849, 2.334),
                "7ème": (48.856, 2.312), "8ème": (48.875, 2.309), "9ème": (48.878, 2.337),
                "10ème": (48.876, 2.362),
            }
            max_count = arr_counts_map["count"].max()
            for _, row in arr_counts_map.iterrows():
                coords = arr_coords.get(row["arrondissement"])
                if coords:
                    folium.CircleMarker(
                        location=coords,
                        radius=10 + 20 * (row["count"] / max_count),
                        popup=f"{row['arrondissement']}: {row['count']} listings",
                        color=UBER_GREEN,
                        fill=True,
                        fill_color=UBER_GREEN,
                        fill_opacity=0.6,
                    ).add_to(m)

    except Exception as e:
        st.warning(f"Map rendering issue: {e}")

    st_folium(m, width=900, height=500)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# PAGE 4 — Sales Priority Simulator
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
elif page == "Sales Priority Simulator":
    st.title("Sales Priority Simulator")
    st.caption("Adjust weights to match your team's current focus — recalculates arrondissement priority in real time")

    st.caption(
        "Adjust weights to match your team's current focus — e.g. raise the delivery fee weight "
        "if you're running a €0 promo campaign."
    )

    col_sliders, col_result = st.columns([1, 2])

    with col_sliders:
        st.subheader("Weight inputs")

        w_density = st.slider(
            "Low Deliveroo density",
            min_value=0.0, max_value=1.0, value=0.4, step=0.05,
            help="Weight for areas where Deliveroo has fewer listings — more room for Uber to win",
        )
        w_fee = st.slider(
            "High avg delivery fee",
            min_value=0.0, max_value=1.0, value=0.3, step=0.05,
            help="Weight for areas where Deliveroo charges high fees — best ROI for a €0 promo",
        )
        w_diversity = st.slider(
            "Low cuisine diversity",
            min_value=0.0, max_value=1.0, value=0.3, step=0.05,
            help="Weight for areas where Deliveroo has few cuisine categories — more gaps to fill",
        )

        total_weight = w_density + w_fee + w_diversity
        if abs(total_weight - 1.0) > 0.01:
            st.warning(f"Weights sum to {total_weight:.2f} — will auto-normalise to 1.0")

    # compute priority score from filtered data
    arr_stats = df_f.groupby("arrondissement").agg(
        listing_count=("name", "count"),
        avg_fee=("delivery_fee", "mean"),
        cuisine_count=("cuisine_type", "nunique"),
    ).reset_index()

    if len(arr_stats) < 2:
        st.info("Select more arrondissements to see rankings.")
    else:
        # normalise each component 0–10, then apply weights
        def norm_col(series, invert=False):
            mn, mx = series.min(), series.max()
            if mx == mn:
                return pd.Series([5.0] * len(series), index=series.index)
            normed = 10.0 * (series - mn) / (mx - mn)
            return (10 - normed) if invert else normed

        arr_stats["density_score"] = norm_col(arr_stats["listing_count"], invert=True)
        arr_stats["fee_score"] = norm_col(arr_stats["avg_fee"], invert=False)
        arr_stats["diversity_score"] = norm_col(arr_stats["cuisine_count"], invert=True)

        # normalise weights
        total_w = w_density + w_fee + w_diversity
        if total_w == 0:
            total_w = 1.0
        w_d, w_f, w_dv = w_density / total_w, w_fee / total_w, w_diversity / total_w

        arr_stats["raw_score"] = (
            w_d * arr_stats["density_score"]
            + w_f * arr_stats["fee_score"]
            + w_dv * arr_stats["diversity_score"]
        )

        # rescale to 1–10
        mn, mx = arr_stats["raw_score"].min(), arr_stats["raw_score"].max()
        if mx == mn:
            arr_stats["priority_score"] = 5.0
        else:
            arr_stats["priority_score"] = 1 + 9 * (arr_stats["raw_score"] - mn) / (mx - mn)

        arr_stats["priority_score"] = arr_stats["priority_score"].round(1)
        arr_stats["avg_fee"] = arr_stats["avg_fee"].round(2)
        arr_stats = arr_stats.sort_values("priority_score", ascending=False).reset_index(drop=True)
        arr_stats.index = arr_stats.index + 1  # 1-based rank

        with col_result:
            st.subheader("Arrondissement priority ranking")

            display_cols = ["arrondissement", "priority_score", "listing_count", "avg_fee", "cuisine_count"]
            display_names = {
                "arrondissement": "Arrondissement",
                "priority_score": "Priority (1–10)",
                "listing_count": "Deliveroo listings",
                "avg_fee": "Avg fee (€)",
                "cuisine_count": "Cuisine diversity",
            }

            result_df = arr_stats[display_cols].rename(columns=display_names)

            def colour_score(val):
                if isinstance(val, float) and val >= 7:
                    return "background-color: #06C167; color: black; font-weight: bold"
                elif isinstance(val, float) and val >= 5:
                    return "background-color: #27AE60; color: white"
                return ""

            st.dataframe(
                result_df.style.applymap(colour_score, subset=["Priority (1–10)"]),
                use_container_width=True,
                height=420,
            )

            # waterfall chart
            fig_priority = px.bar(
                arr_stats,
                x="arrondissement",
                y="priority_score",
                color="priority_score",
                color_continuous_scale=[[0, "#2C3E50"], [0.5, "#27AE60"], [1, UBER_GREEN]],
                title="Sales priority score by arrondissement",
                labels={"arrondissement": "Arrondissement", "priority_score": "Score (1–10)"},
                template=PLOTLY_TEMPLATE,
                text="priority_score",
            )
            fig_priority.update_traces(textposition="outside")
            fig_priority.update_layout(coloraxis_showscale=False, xaxis_tickangle=-30)
            st.plotly_chart(fig_priority, use_container_width=True)

            st.download_button(
                label="Export ranked table as CSV",
                data=result_df.to_csv(index=True),
                file_name="uber_paris_sales_priority.csv",
                mime="text/csv",
            )
