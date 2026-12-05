
"""
config.py — settings and the dashboard's color theme.
Supports local .env and Streamlit Cloud Secrets.
"""
import os
from dotenv import load_dotenv

# Load local environment variables (for desktop development)
load_dotenv()

# Read API key from local .env first
API_KEY = os.getenv("API_KEY", "")

# If no local key exists, try Streamlit Cloud Secrets
if not API_KEY:
    try:
        import streamlit as st
        API_KEY = st.secrets.get("API_KEY", "")
    except Exception:
        API_KEY = ""

BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"
AIR_POLLUTION_URL = "https://api.openweathermap.org/data/2.5/air_pollution"
ICON_URL = "https://openweathermap.org/img/wn/{code}@2x.png"

DATA_FILE = "weather_data.csv"
POWERBI_FILE = "powerbi_weather_data.csv"
GRAPH_FOLDER = "graphs"
ICON_CACHE_FOLDER = "icon_cache"

# ---------- Dashboard theme (navy / card style) ----------
BG_COLOR = "#0b1220"
SIDEBAR_COLOR = "#0d1526"
PANEL_COLOR = "#121b2e"
CARD_COLOR = "#121b2e"
CARD_BORDER = "#1e2a41"

FG_COLOR = "#e8edf5"
MUTED_COLOR = "#8b93a7"
ACCENT_COLOR = "#3b7cf5"
ALERT_COLOR = "#ff5f56"
SUCCESS_COLOR = "#34c76f"
WARNING_COLOR = "#ffb300"

ORANGE_ICON = "#f0793c"
BLUE_ICON = "#3aa0ff"
GREEN_ICON = "#34c76f"
TEAL_ICON = "#22c1c3"

BUTTON_BG = ACCENT_COLOR
BUTTON_FG = "#ffffff"
BUTTON_ACTIVE_BG = "#2f68d6"
BUTTON_ACTIVE_FG = "#ffffff"
ENTRY_BG = "#0f1830"

FONT_FAMILY = "Segoe UI"
