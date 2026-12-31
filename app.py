"""Streamlit dashboard for live and historical weather observations."""
from __future__ import annotations

import logging

import pandas as pd
import plotly.express as px
import streamlit as st

from weather_pipeline.database import DEFAULT_DB_PATH, initialize_database, load_weather
from weather_pipeline.pipeline import run_pipeline

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
LOGGER = logging.getLogger(__name__)

st.set_page_config(page_title="Weather Monitor | India", page_icon="🌦️", layout="wide")
st.markdown("""
<style>
    :root {
      color-scheme: light;
      --weather-ink: #172B4D;
      --weather-muted: #46566F;
      --weather-border: #CCD6E2;
      --weather-surface: #FFFFFF;
      --weather-canvas: #F4F7FB;
      --weather-accent: #087E8B;
    }
    html, body, [data-testid="stAppViewContainer"], .stApp {
      color: var(--weather-ink) !important;
      background: var(--weather-canvas) !important;
    }
    [data-testid="stHeader"] { background: rgba(244,247,251,.96) !important; }
    [data-testid="stAppViewContainer"] *, [data-testid="stSidebar"] * {
      color: var(--weather-ink);
    }
    h1, h2, h3, h4, p, label, small, .stMarkdown, [data-testid="stCaptionContainer"] {
      color: var(--weather-ink) !important;
    }
    .hero {
      padding: clamp(1rem, 3vw, 1.6rem); border-radius: 18px;
      color: #FFFFFF !important;
      background: linear-gradient(115deg,#123b63,#176b84 68%,#087e8b);
      margin-bottom: 1.1rem; box-shadow: 0 8px 24px #163b5b18;
    }
    .hero h1, .hero h1 [data-heading-text], .hero p { color: #FFFFFF !important; }
    .hero h1 { margin: 0; font-size: clamp(1.55rem, 3vw, 2rem); }
    .hero p { margin: .35rem 0 0; opacity: 1; }
    div[data-testid="stMetric"] {
      background: var(--weather-surface) !important; border: 1px solid #DCE4ED;
      padding: 14px 16px; border-radius: 14px; box-shadow: 0 3px 12px #163b5b0b;
    }
    [data-testid="stMetricLabel"], [data-testid="stMetricValue"],
    [data-testid="stMetricDelta"] { color: var(--weather-ink) !important; }
    section[data-testid="stSidebar"] {
      background: #EAF0F6 !important; border-right: 1px solid var(--weather-border);
    }
    section[data-testid="stSidebar"] p, section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] label { color: var(--weather-ink) !important; }
    button[kind="primary"] {
      background: #087E8B !important; border: 1px solid #087E8B !important;
    }
    button[kind="primary"] *, button[kind="primary"] p { color: #FFFFFF !important; }
    button[kind="secondary"], [data-testid="stDownloadButton"] button {
      background: #FFFFFF !important; border-color: #AAB8C8 !important;
    }
    /* BaseWeb renders menus in a portal outside the sidebar/container tree. */
    div[data-baseweb="select"] > div, div[data-baseweb="input"] > div,
    div[data-baseweb="textarea"] > div {
      background: #FFFFFF !important; border-color: #AAB8C8 !important;
    }
    div[data-baseweb="select"] *, div[data-baseweb="input"] input,
    div[data-baseweb="textarea"] textarea { color: var(--weather-ink) !important; }
    ul[role="listbox"], div[role="listbox"], ul[role="listbox"] li,
    div[data-baseweb="popover"] {
      color: var(--weather-ink) !important; background: #FFFFFF !important;
    }
    li[role="option"] { color: var(--weather-ink) !important; }
    li[role="option"]:hover, li[role="option"][aria-selected="true"] {
      background: #E6F3F4 !important; color: #123B4A !important;
    }
    input, textarea { color: var(--weather-ink) !important; background: #FFFFFF !important; }
    input::placeholder, textarea::placeholder { color: #5D6D82 !important; opacity: 1; }
    [data-testid="stExpander"] {
      background: #FFFFFF !important; border: 1px solid #DCE4ED !important;
      border-radius: 12px;
    }
    [data-testid="stDataFrame"] {
      background: #FFFFFF !important; border: 1px solid #DCE4ED; border-radius: 12px;
      overflow: hidden;
    }
    [data-testid="stDataFrame"] canvas { color-scheme: light; }
    [data-testid="stAlert"] { color: var(--weather-ink) !important; }
    /* Streamlit's responsive column wrappers use the stColumn test id. */
    @media (max-width: 850px) {
      [data-testid="stHorizontalBlock"] { flex-wrap: wrap; gap: .75rem; }
      [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
        min-width: min(100%, 270px) !important; flex: 1 1 270px !important;
      }
    }
    @media (max-width: 580px) {
      [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
        min-width: 100% !important; flex: 1 1 100% !important;
      }
    }
</style>
<div class="hero"><h1>🌦️ Weather Monitor</h1>
<p>Current conditions and observation history across five Indian cities</p></div>
""", unsafe_allow_html=True)

try:
    initialize_database(DEFAULT_DB_PATH)
except Exception as exc:
    LOGGER.exception("Database initialization failed")
    st.error(f"Could not initialize the weather database: {exc}")
    st.stop()

with st.sidebar:
    st.subheader("Data controls")
    st.caption("Pull the latest available conditions from Open-Meteo.")
    fetch_clicked = st.button("↻ Fetch latest weather", type="primary", use_container_width=True)
    st.divider()
    st.caption("Units: °C · % humidity · km/h wind")
    st.caption("Source: Open-Meteo Forecast API")

if fetch_clicked:
    with st.spinner("Fetching live observations for all cities…"):
        try:
            clean_count, inserted_count = run_pipeline(DEFAULT_DB_PATH)
            if clean_count == 0:
                st.warning("The API did not return usable observations. Check your connection and try again.")
            else:
                st.success(f"Fetched {clean_count} clean observations; saved {inserted_count} new records.")
        except Exception as exc:
            LOGGER.exception("Pipeline run failed")
            st.error(f"The weather update failed: {exc}")

try:
    weather = load_weather(DEFAULT_DB_PATH)
except Exception as exc:
    LOGGER.exception("Could not load weather history")
    st.error(f"Could not read weather history: {exc}")
    st.stop()

if weather.empty:
    st.info("No observations have been saved yet. Select **Fetch latest weather** in the sidebar to load live data.")
    st.stop()

weather["observed_at"] = pd.to_datetime(weather["observed_at"], utc=True, errors="coerce")
weather = weather.dropna(subset=["observed_at"])
latest = weather.sort_values("observed_at").groupby("city", as_index=False).tail(1).sort_values("city")

st.subheader("Latest conditions")
city_names = latest["city"].tolist()
selected_city = st.selectbox("City for the summary cards", city_names, label_visibility="collapsed")
selected = latest.loc[latest["city"] == selected_city].iloc[0]
metric_cols = st.columns(4)
metric_cols[0].metric("City", selected_city)
metric_cols[1].metric("Temperature", f"{selected['temperature_c']:.1f} °C")
metric_cols[2].metric("Humidity", f"{selected['humidity_pct']:.0f}%")
metric_cols[3].metric("Wind speed", f"{selected['wind_speed_kmh']:.1f} km/h")
st.caption(f"Observation time (UTC): {selected['observed_at'].strftime('%Y-%m-%d %H:%M')}")

left, right = st.columns(2, gap="large")
with left:
    st.subheader("Temperature comparison")
    fig = px.bar(latest.sort_values("temperature_c", ascending=False), x="city", y="temperature_c",
                 color="temperature_c", color_continuous_scale="Tealgrn", text_auto=".1f",
                 labels={"city": "City", "temperature_c": "Temperature (°C)"})
    fig.update_layout(margin=dict(l=10, r=10, t=25, b=10), coloraxis_showscale=False,
                      template="plotly_white", paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
                      font=dict(family="Arial, sans-serif", size=13, color="#172B4D"),
                      hoverlabel=dict(bgcolor="#FFFFFF", bordercolor="#AAB8C8",
                                      font=dict(color="#172B4D", size=13)))
    fig.update_xaxes(color="#172B4D", title_font_color="#172B4D", tickfont_color="#172B4D",
                     gridcolor="#E6ECF2", zerolinecolor="#CCD6E2")
    fig.update_yaxes(color="#172B4D", title_font_color="#172B4D", tickfont_color="#172B4D",
                     gridcolor="#E6ECF2", zerolinecolor="#CCD6E2")
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Temperature history")
    city_history = weather.loc[weather["city"] == selected_city].sort_values("observed_at")
    city_history = city_history.assign(
        observed_label=city_history["observed_at"].dt.strftime("%Y-%m-%d %H:%M")
    )
    # Categorical timestamps avoid misleading subsecond ticks for sparse history.
    history_fig = px.line(city_history, x="observed_label", y="temperature_c", markers=True,
                          labels={"observed_label": "Observed at (UTC)",
                                  "temperature_c": "Temperature (°C)"})
    history_fig.update_traces(line_color="#168b91", marker_size=7)
    history_fig.update_layout(margin=dict(l=10, r=10, t=25, b=10), template="plotly_white",
                              paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
                              font=dict(family="Arial, sans-serif", size=13, color="#172B4D"),
                              hoverlabel=dict(bgcolor="#FFFFFF", bordercolor="#AAB8C8",
                                              font=dict(color="#172B4D", size=13)),
                              legend=dict(font=dict(color="#172B4D"), bgcolor="#FFFFFF"))
    history_fig.update_xaxes(color="#172B4D", title_font_color="#172B4D", tickfont_color="#172B4D",
                             gridcolor="#E6ECF2", zerolinecolor="#CCD6E2", tickangle=-30,
                             automargin=True, type="category")
    history_fig.update_yaxes(color="#172B4D", title_font_color="#172B4D", tickfont_color="#172B4D",
                             gridcolor="#E6ECF2", zerolinecolor="#CCD6E2")
    st.plotly_chart(history_fig, use_container_width=True)

st.subheader("Historical weather records")
with st.expander("Filter records", expanded=True):
    filter_col1, filter_col2 = st.columns(2)
    chosen_cities = filter_col1.multiselect("Cities", sorted(weather["city"].unique()), default=sorted(weather["city"].unique()))
    record_limit = filter_col2.selectbox("Rows to display", [25, 50, 100, "All"], index=1)
filtered = weather.loc[weather["city"].isin(chosen_cities)].sort_values("observed_at", ascending=False)
if record_limit != "All":
    filtered = filtered.head(int(record_limit))
st.dataframe(
    filtered.assign(observed_at=filtered["observed_at"].dt.strftime("%Y-%m-%d %H:%M UTC"))
    .rename(columns={"city": "City", "observed_at": "Observed at", "temperature_c": "Temperature (°C)",
                     "humidity_pct": "Humidity (%)", "wind_speed_kmh": "Wind (km/h)"}),
    use_container_width=True, hide_index=True,
)
