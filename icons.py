"""
icons.py — downloads OpenWeatherMap's own weather icons (the little
sun/cloud/rain pictures) and caches them locally so we don't
re-download every time. Falls back to an emoji if offline.
"""

import os
import requests
from PIL import Image, ImageTk
import config

_cache = {}  # icon_code+size -> ImageTk.PhotoImage (kept in memory too)

_EMOJI_FALLBACK = {
    "01": "☀️", "02": "⛅", "03": "☁️", "04": "☁️",
    "09": "🌧️", "10": "🌦️", "11": "⛈️", "13": "❄️", "50": "🌫️",
}

_CONDITION_EMOJI = {
    "Clear": "☀️", "Clouds": "☁️", "Rain": "🌧️", "Drizzle": "🌦️",
    "Thunderstorm": "⛈️", "Snow": "❄️", "Mist": "🌫️", "Haze": "🌫️", "Fog": "🌫️",
}


def get_emoji_for_condition(condition):
    """Emoji lookup by condition name (used where we only have text, not an icon code)."""
    return _CONDITION_EMOJI.get(condition, "🌡️")


def get_icon(icon_code, size=64):
    """Returns a Tkinter-compatible image for a given OWM icon code (e.g. '02d')."""
    key = f"{icon_code}_{size}"
    if key in _cache:
        return _cache[key]

    os.makedirs(config.ICON_CACHE_FOLDER, exist_ok=True)
    local_path = os.path.join(config.ICON_CACHE_FOLDER, f"{icon_code}.png")

    if not os.path.exists(local_path):
        try:
            url = config.ICON_URL.format(code=icon_code)
            response = requests.get(url, timeout=8)
            if response.status_code == 200:
                with open(local_path, "wb") as f:
                    f.write(response.content)
        except requests.exceptions.RequestException:
            pass  # we'll fall back to emoji below

    if os.path.exists(local_path):
        img = Image.open(local_path).convert("RGBA").resize((size, size), Image.LANCZOS)
        photo = ImageTk.PhotoImage(img)
        _cache[key] = photo
        return photo

    return None  # caller should show the emoji fallback instead


def get_emoji(icon_code):
    """Text emoji fallback if the icon image couldn't be downloaded."""
    return _EMOJI_FALLBACK.get(icon_code[:2], "🌡️")
