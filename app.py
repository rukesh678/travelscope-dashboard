import streamlit as st
import pandas as pd
import plotly.express as px
import requests
from bs4 import BeautifulSoup

# =====================================================
# PAGE CONFIG
# =====================================================
st.set_page_config(layout="wide")

st.markdown("""
<h1 style='text-align: center;'>
✈️ Global Travel Intelligence Dashboard
</h1>

<p style='text-align: center; color: gray;'>
Global tourism trends • Budget insights • Solo travel intelligence • Passport mobility
</p>
""", unsafe_allow_html=True)


# =====================================================
# 🎨 TAB STYLING
# =====================================================

st.markdown("""
<style>

/* Tab container background */
.stTabs [data-baseweb="tab-list"] {
    background-color: #f5f7fa;
    padding: 8px;
    border-radius: 12px;
    gap: 10px;
}

/* Individual tabs */
.stTabs [data-baseweb="tab"] {
    background-color: white;
    padding: 10px 18px;
    border-radius: 10px;
    font-weight: 600;
    border: 1px solid #e0e0e0;
}

/* Active tab highlight */
.stTabs [aria-selected="true"] {
    background-color: #ff4b4b;
    color: white;
    border: none;
}

/* Hover effect */
.stTabs [data-baseweb="tab"]:hover {
    background-color: #ffe5e5;
    color: black;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 🌍 LIVE TOURISM SCRAPER
# =====================================================
@st.cache_data(ttl=86400)
def get_tourism_data():

    url = "https://en.wikipedia.org/wiki/World_Tourism_rankings"
    headers = {"User-Agent": "Mozilla/5.0"}

    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")

    table = soup.find_all("table", class_="wikitable")[0]
    rows = table.find_all("tr")[1:]

    data = []

    for row in rows:
        cols = row.find_all("td")

        if len(cols) >= 2:
            country = cols[0].text.strip()
            visitors = cols[1].text.strip()

            data.append({
                "Country": country,
                "Visitors": visitors
            })

    df = pd.DataFrame(data)

    df["Visitors"] = (
        df["Visitors"]
        .astype(str)
        .str.replace(",", "")
    )

    df["Visitors"] = pd.to_numeric(df["Visitors"], errors="coerce")

    return df


tourism = get_tourism_data()

# =====================================================
# 🌎 REGION CLASSIFICATION
# =====================================================
region_map = {
    "France": "Europe",
    "Spain": "Europe",
    "Italy": "Europe",
    "Germany": "Europe",
    "United Kingdom": "Europe",
    "Portugal": "Europe",

    "USA": "Americas",
    "Mexico": "Americas",

    "China": "Asia",
    "Thailand": "Asia",
    "Japan": "Asia",
    "India": "Asia",
    "Indonesia": "Asia",
    "Vietnam": "Asia",

    "UAE": "Middle East",
    "Turkey": "Middle East",

    "South Africa": "Africa"
}

tourism["Region"] = tourism["Country"].map(region_map)
tourism["Region"] = tourism["Region"].fillna("Other")

# =====================================================
# STATIC DATA LOAD
# =====================================================
costs = pd.read_csv("travel_costs.csv")
visa = pd.read_csv("visa_free.csv")
solo = pd.read_csv("solo_travel.csv")

# =====================================================
# SIDEBAR FILTERS
# =====================================================
st.sidebar.markdown("## 🧭 Explore Dashboard")
st.sidebar.markdown(
    "Use filters to customize tourism, budget, and travel insights."
)

st.sidebar.header("🎛️ Filters")

region_filter = st.sidebar.multiselect(
    "Select Region",
    tourism["Region"].unique(),
    default=tourism["Region"].unique()
)

filtered_tourism = tourism[
    tourism["Region"].isin(region_filter)
]

budget_filter = st.sidebar.multiselect(
    "Budget Level",
    costs["Budget Level"].unique(),
    default=costs["Budget Level"].unique()
)

filtered_costs = costs[
    costs["Budget Level"].isin(budget_filter)
]

# =====================================================
# KPI SECTION (4 CARDS)
# =====================================================
kpi_style = """
<style>
.kpi-card {
    background-color: #ffffff;
    padding: 15px;
    border-radius: 12px;
    box-shadow: 0px 2px 6px rgba(0,0,0,0.1);
    text-align: center;
}
</style>
"""
st.markdown(kpi_style, unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)

col1.markdown(f"""
<div class="kpi-card">
🌍 <b>Countries Covered</b><br>
<h2>{filtered_tourism['Country'].nunique()}</h2>
</div>
""", unsafe_allow_html=True)

col2.markdown(f"""
<div class="kpi-card">
✈️ <b>Total Visitors</b><br>
<h2>{filtered_tourism['Visitors'].sum():,.0f} M</h2>
</div>
""", unsafe_allow_html=True)

top_country = filtered_tourism.sort_values(
    "Visitors", ascending=False
).iloc[0]["Country"]

col3.markdown(f"""
<div class="kpi-card">
🥇 <b>#1 Destination</b><br>
<h2>{top_country}</h2>
</div>
""", unsafe_allow_html=True)

avg_visitors = filtered_tourism["Visitors"].mean()

col4.markdown(f"""
<div class="kpi-card">
📊 <b>Avg Visitors</b><br>
<h2>{avg_visitors:,.0f} M</h2>
</div>
""", unsafe_allow_html=True)

# =====================================================
# TABS LAYOUT
# =====================================================
tab1, tab2, tab3, tab4 = st.tabs([
    "🌍 Tourism Map",
    "📊 Regional Analytics",
    "💰 Cost Explorer",
    "🧍 Solo & Visa Index"
])

# =====================================================
# TAB 1 — MAP + LEADERBOARD
# =====================================================
with tab1:

    st.subheader("🌍 Global Tourism Heatmap")
    st.info(
    "🌍 Europe dominates global tourism demand, led by France & Spain. "
    "Asia & Middle East show emerging growth trends."
)

    fig_map = px.choropleth(
        filtered_tourism,
        locations="Country",
        locationmode="country names",
        color="Visitors",
        color_continuous_scale="YlOrRd",
        hover_name="Country",
        hover_data={"Visitors": ":,."},
    )

    fig_map.update_layout(
        geo=dict(
            showframe=False,
            showcoastlines=True,
            coastlinecolor="Black",
            showland=True,
            landcolor="#f5f5f5",
            showocean=True,
            oceancolor="#e6f2ff",
            projection_scale=1.2
        ),
        coloraxis_colorbar=dict(
            title="Visitors (Millions)"
        )
    )

    st.plotly_chart(fig_map, use_container_width=True)

    st.subheader("🥇 Top Tourism Destinations")

    leaderboard = filtered_tourism.sort_values(
        "Visitors", ascending=False
    ).head(10)

    leaderboard = leaderboard.reset_index(drop=True)
leaderboard.index += 1

def medal(rank):
    if rank == 1: return "🥇"
    if rank == 2: return "🥈"
    if rank == 3: return "🥉"
    return ""

leaderboard["Rank"] = leaderboard.index
leaderboard["Medal"] = leaderboard["Rank"].apply(medal)

st.dataframe(
    leaderboard[["Rank","Medal","Country","Visitors"]],
    use_container_width=True
)

# =====================================================
# TAB 2 — REGION INSIGHTS
# =====================================================
with tab2:

    st.subheader("📊 Tourism Demand by Region")

    region_summary = (
        filtered_tourism
        .groupby("Region")["Visitors"]
        .sum()
        .reset_index()
    )

    fig_region = px.bar(
        region_summary,
        x="Visitors",
        y="Region",
        orientation="h",
        color="Region",
        title="Visitors by Region"
    )

    st.plotly_chart(fig_region, use_container_width=True)

    st.subheader("🌎 Region Legend")

    legend_df = pd.DataFrame({
        "Region": tourism["Region"].unique()
    })

    st.dataframe(legend_df, use_container_width=True)

# =====================================================
# TAB 3 — COSTS
# =====================================================
with tab3:

    st.subheader("💰 Average Daily Travel Budget")

    fig_cost = px.bar(
        filtered_costs.sort_values("Avg Daily Cost"),
        x="Avg Daily Cost",
        y="Country",
        orientation="h",
        color="Budget Level",
        title="Daily Budget Comparison"
    )

    fig_cost.update_traces(
        texttemplate="$%{x}",
        textposition="outside"
    )

    st.plotly_chart(fig_cost, use_container_width=True)

# =====================================================
# TAB 4 — SOLO + VISA
# =====================================================
with tab4:

    st.subheader("🧍 Solo Travel Destinations")

    fig_solo = px.scatter(
        solo,
        x="Solo Score",
        y="Country",
        size="Solo Score",
        color="Safety",
        hover_data=["Popular For"],
    )

    st.plotly_chart(fig_solo, use_container_width=True)

    st.subheader("🛂 Passport Strength")

    fig_visa = px.bar(
        visa.sort_values("Visa Free Countries"),
        x="Visa Free Countries",
        y="Country",
        orientation="h"
    )

    st.plotly_chart(fig_visa, use_container_width=True)




