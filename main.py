"""
WeatherInsight — Streamlit edition
Browser-based deployment of the original desktop project.
Core weather API, data storage, forecasting, air-quality and ML modules are reused.
"""
from datetime import datetime
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import config
import weather_api
import data_manager
import forecast_manager
import air_quality
import ml_model

# Streamlit Cloud secrets take precedence; local .env remains supported.
try:
    secret_key = st.secrets.get("API_KEY", "")
except Exception:
    secret_key = ""
if secret_key:
    config.API_KEY = secret_key
else:
    config.API_KEY = os.getenv("API_KEY") or config.API_KEY

st.set_page_config(
    page_title="WeatherInsight | Weather Intelligence",
    page_icon="🌦️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Visual system ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
:root { --bg:#080f1d; --panel:#111c2e; --panel2:#142238; --line:#243650; --text:#edf4ff; --muted:#93a4bb; --blue:#65a7ff; --cyan:#58d6d0; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background: radial-gradient(ellipse at 15% 0%, #152b49 0%, #080f1d 48%); color:var(--text); }
[data-testid="stSidebar"] { background:linear-gradient(180deg,#0c1728,#0a1220); border-right:1px solid #20314a; }
[data-testid="stHeader"] { background:rgba(8,15,29,.72); }
h1,h2,h3 { font-family:'Space Grotesk',sans-serif; letter-spacing:-.035em; color:#f3f7ff; }
h1 { font-size:2.35rem!important; }
p, label, .stMarkdown { color:#d5e0ef; }
[data-testid="stMetric"] { background:linear-gradient(145deg,#14243a,#101b2d); border:1px solid #263a56; padding:17px 18px; border-radius:16px; }
[data-testid="stMetricLabel"] { color:#9fb1c8!important; }
[data-testid="stMetricValue"] { color:#f4f8ff!important; }
div.stButton > button, div.stFormSubmitButton > button { border-radius:10px; border:1px solid #4d8fe6; background:linear-gradient(120deg,#347bd7,#2563b8); color:white; font-weight:700; padding:.55rem 1rem; }
div.stButton > button:hover, div.stFormSubmitButton > button:hover { border-color:#7bb7ff; color:white; background:#2868bd; }
[data-testid="stDataFrame"], [data-testid="stTable"] { border:1px solid #263a56; border-radius:12px; overflow:hidden; }
.insight-card { background:linear-gradient(145deg,rgba(20,36,58,.96),rgba(14,25,42,.96)); border:1px solid #263a56; border-radius:18px; padding:20px 22px; min-height:128px; }
.eyebrow { color:#73b4ff; text-transform:uppercase; letter-spacing:.14em; font-size:.72rem; font-weight:700; }
.hero-temp { font-family:'Space Grotesk'; font-size:4.1rem; line-height:1; font-weight:700; color:#fff; }
.muted { color:#9aacc3; }
hr { border-color:#263a56; }
</style>
""", unsafe_allow_html=True)

# ---------- Session state ----------
if "weather" not in st.session_state:
    st.session_state.weather = None
if "forecast" not in st.session_state:
    st.session_state.forecast = None
if "air" not in st.session_state:
    st.session_state.air = None
if "page" not in st.session_state:
    st.session_state.page = "Overview"

def get_flag(code):
    if not code or len(code) != 2:
        return ""
    return "".join(chr(127397 + ord(c.upper())) for c in code)

def load_current(city):
    if not config.API_KEY:
        st.error("OpenWeatherMap API key is missing. Add API_KEY to Streamlit Secrets before searching.")
        return
    try:
        with st.spinner(f"Fetching live weather for {city}..."):
            current = weather_api.get_weather(city.strip())
            forecast = weather_api.get_forecast(current["lat"], current["lon"])
            try:
                air = weather_api.get_air_quality(current["lat"], current["lon"])
            except Exception:
                air = None
            data_manager.save_weather_data(current)
        st.session_state.weather = current
        st.session_state.forecast = forecast
        st.session_state.air = air
        st.session_state.last_city = current["city"]
        st.success(f"Weather updated for {current['city']}.")
    except Exception as exc:
        st.error(str(exc))

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("## 🌦️ WeatherInsight")
    st.caption("WEATHER DATA · ANALYTICS · ML")
    st.divider()
    pages = ["Overview", "History", "Visualizations", "ML Predictions", "About"]
    selected = st.radio("WORKSPACE", pages, index=pages.index(st.session_state.page), label_visibility="visible")
    st.session_state.page = selected
    st.divider()
    st.markdown("**Search a location**")
    with st.form("city_search", clear_on_submit=False):
        city_query = st.text_input("City name", value=st.session_state.get("last_city", "Kathmandu"), placeholder="e.g. Kathmandu")
        submitted = st.form_submit_button("↗  Get weather", use_container_width=True)
    if submitted and city_query.strip():
        load_current(city_query)
    st.divider()
    key_ok = bool(config.API_KEY)
    st.markdown(f"**API connection**  {'🟢 Configured' if key_ok else '🟠 Needs API key'}")
    st.caption("Data powered by OpenWeatherMap")

weather = st.session_state.weather

# ---------- Header ----------
st.markdown('<div class="eyebrow">PERSONAL WEATHER INTELLIGENCE</div>', unsafe_allow_html=True)
st.title(st.session_state.page)
st.markdown('<p class="muted">Live conditions, atmospheric insights and data-driven trends in one workspace.</p>', unsafe_allow_html=True)

if st.session_state.page == "Overview":
    if weather is None:
        st.markdown("""
        <div class="insight-card">
          <div class="eyebrow">WELCOME TO WEATHERINSIGHT</div>
          <h2 style="margin:.55rem 0 .35rem">Understand the weather beyond the forecast.</h2>
          <p class="muted">Search a city from the sidebar to load live conditions, a five-day outlook, air-quality insights and historical analytics.</p>
        </div>
        """, unsafe_allow_html=True)
        st.info("Start by searching for a city in the left sidebar. Your first search will also be saved to local weather history.")
    else:
        c1, c2 = st.columns([1.35, 1])
        with c1:
            st.markdown(f"""
            <div class="insight-card">
              <div class="eyebrow">CURRENT CONDITIONS · {weather['country']}</div>
              <h2 style="margin:.45rem 0">{weather['city']} {get_flag(weather['country'])}</h2>
              <div class="hero-temp">{weather['temperature']:.1f}°<span style="font-size:1.6rem">C</span></div>
              <h3 style="margin:.55rem 0 .15rem">{weather['weather_description']}</h3>
              <p class="muted">Feels like {weather['feels_like']:.1f}°C · Updated {weather['timestamp']}</p>
            </div>
            """, unsafe_allow_html=True)
        with c2:
            st.markdown('<div class="insight-card"><div class="eyebrow">ATMOSPHERIC SNAPSHOT</div>', unsafe_allow_html=True)
            st.metric("🌡️ Dew point", f"{data_manager.calculate_dew_point(weather['temperature'], weather['humidity']):.1f} °C")
            st.metric("☀️ Sunrise", datetime.fromtimestamp(weather["sunrise"] + weather["timezone_offset"]).strftime("%H:%M"))
            st.metric("🌙 Sunset", datetime.fromtimestamp(weather["sunset"] + weather["timezone_offset"]).strftime("%H:%M"))
            st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("### Weather metrics")
        m = st.columns(4)
        m[0].metric("Feels like", f"{weather['feels_like']:.1f} °C")
        m[1].metric("Humidity", f"{weather['humidity']} %")
        m[2].metric("Pressure", f"{weather['pressure']} hPa")
        m[3].metric("Wind speed", f"{weather['wind_speed']} m/s")
        m2 = st.columns(3)
        m2[0].metric("Visibility", f"{weather['visibility']/1000:.1f} km" if isinstance(weather["visibility"], (int,float)) else "N/A")
        m2[1].metric("Cloud cover", f"{weather['clouds']} %")
        m2[2].metric("Wind direction", f"{weather['wind_deg']}°")

        st.markdown("### Air quality")
        if st.session_state.air:
            aq = air_quality.analyze(st.session_state.air["components"])
            a,b,c,d = st.columns(4)
            a.metric("US AQI · PM2.5", aq["aqi"], aq["label"])
            b.metric("PM2.5", f"{aq['pm25']:.1f} µg/m³")
            c.metric("PM10", f"{aq['pm10']:.1f} µg/m³")
            d.metric("Ozone", f"{aq['o3']:.1f} µg/m³")
            st.caption("AQI is estimated from PM2.5 using the EPA breakpoint interpolation described in this project.")
        else:
            st.info("Air-quality data is currently unavailable for this location.")

        st.markdown("### Five-day forecast")
        try:
            daily = forecast_manager.build_daily_forecast(st.session_state.forecast or [], days=5)
            if daily:
                cols = st.columns(len(daily))
                for col, day in zip(cols, daily):
                    with col:
                        icon = "🌤️"
                        st.markdown(f"""<div class="insight-card" style="text-align:center;min-height:120px">
                        <div class="eyebrow">{day['day_label']}</div>
                        <div style="font-size:1.8rem;margin:.5rem">{icon}</div>
                        <div style="font-weight:700">{day['high']:.0f}° / {day['low']:.0f}°</div>
                        <div class="muted">{day['condition']}</div></div>""", unsafe_allow_html=True)
        except Exception as exc:
            st.warning(f"Forecast could not be displayed: {exc}")

        st.markdown("### Recent observations")
        recent = data_manager.get_recent_records(5)
        if not recent.empty:
            st.dataframe(recent, use_container_width=True, hide_index=True)

elif st.session_state.page == "History":
    st.markdown("Explore the observations collected whenever you search for a city.")
    history = data_manager.load_weather_data()
    if history.empty:
        st.info("No observations yet. Search for a city from the sidebar to begin collecting data.")
    else:
        cities = ["All cities"] + sorted(history["city"].dropna().unique().tolist())
        chosen = st.selectbox("Filter by city", cities)
        filtered = history if chosen == "All cities" else history[history["city"] == chosen]
        a,b,c = st.columns(3)
        a.metric("Total observations", len(filtered))
        b.metric("Cities tracked", filtered["city"].nunique())
        c.metric("Average temperature", f"{filtered['temperature'].mean():.1f} °C")
        st.dataframe(filtered.sort_values("timestamp", ascending=False), use_container_width=True, hide_index=True)
        st.download_button("⬇ Download history CSV", filtered.to_csv(index=False).encode("utf-8"), "weather_history.csv", "text/csv")

elif st.session_state.page == "Visualizations":
    history = data_manager.load_weather_data()
    if history.empty:
        st.info("No historical data available yet. Search one or more cities to build your dataset.")
    else:
        cities = ["All cities"] + sorted(history["city"].dropna().unique().tolist())
        chosen = st.selectbox("Dataset", cities)
        df = history if chosen == "All cities" else history[history["city"] == chosen]
        if len(df) < 2:
            st.info("Collect at least two observations to view trends.")
        else:
            left,right = st.columns(2)
            with left:
                st.markdown("#### Temperature trend")
                st.line_chart(df.set_index("timestamp")["temperature"], y_label="°C")
            with right:
                st.markdown("#### Humidity trend")
                st.line_chart(df.set_index("timestamp")["humidity"], y_label="%")
            st.markdown("#### Temperature vs humidity")
            st.scatter_chart(df, x="temperature", y="humidity", color="weather_condition")
            st.markdown("#### Weather condition distribution")
            st.bar_chart(df["weather_condition"].value_counts())

elif st.session_state.page == "ML Predictions":
    st.markdown("### Linear Regression temperature estimate")
    st.caption("This is the original project's intentionally simple demonstration model. It learns from the order of collected records; it is not a meteorological forecasting model.")
    history = data_manager.load_weather_data()
    if history.empty:
        st.info("No observations available. Search for a city to collect data.")
    else:
        cities = sorted(history["city"].dropna().unique().tolist())
        chosen = st.selectbox("Choose city dataset", cities)
        df = data_manager.get_city_history(chosen)
        st.metric("Available records", len(df))
        if len(df) < ml_model.MIN_RECORDS:
            st.warning(f"The model needs at least {ml_model.MIN_RECORDS} observations for {chosen}. Collect {ml_model.MIN_RECORDS-len(df)} more.")
        else:
            try:
                X,y = ml_model.prepare_data(df)
                model, mae = ml_model.train_model(X,y)
                predicted = ml_model.predict_temperature(model, len(X))
                a,b = st.columns(2)
                a.metric("Next-record estimate", f"{predicted:.1f} °C")
                b.metric("Mean absolute error", f"{mae:.2f} °C")
                fig, ax = plt.subplots(figsize=(10,4))
                ax.plot(range(len(df)), df["temperature"], marker="o", label="Observed")
                ax.axhline(predicted, linestyle="--", label=f"Estimated {predicted:.1f} °C")
                ax.set_xlabel("Record number")
                ax.set_ylabel("Temperature (°C)")
                ax.set_title("Observed temperatures and next-record estimate")
                ax.grid(alpha=.25)
                ax.legend()
                st.pyplot(fig, use_container_width=True)
                plt.close(fig)
            except Exception as exc:
                st.error(f"Model could not be trained: {exc}")

elif st.session_state.page == "About":
    st.markdown("""
    <div class="insight-card">
      <div class="eyebrow">PROJECT OVERVIEW</div>
      <h2>WeatherInsight — Weather Data Analysis & Prediction System</h2>
      <p class="muted">A Python weather analytics project combining live weather data, historical observation storage, visualization and a simple machine-learning demonstration.</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("#### Core capabilities")
    st.markdown("""
    - Live weather conditions from OpenWeatherMap
    - Five-day forecast using the free 3-hour forecast endpoint
    - Air-quality summary with PM2.5-to-US-AQI calculation
    - Historical weather records stored with Pandas and exported for Power BI
    - Temperature and humidity visualizations
    - Linear Regression demonstration with MAE evaluation
    """)
    st.markdown("#### Technology")
    st.write("Python · Streamlit · Requests · Pandas · Matplotlib · Scikit-learn · OpenWeatherMap API")
    st.markdown("#### Data and model notes")
    st.write("The five-day forecast is supplied by OpenWeatherMap. Dew point is calculated locally from temperature and humidity. The ML predictor is intentionally basic and should not be interpreted as a reliable weather forecast.")
    st.markdown("#### Data export")
    st.write("Each successful city search is saved to `weather_data.csv` and the Power BI-friendly export is refreshed as `powerbi_weather_data.csv`.")
