"""
weather_api.py — talks to OpenWeatherMap: current weather, 5-day forecast,
and air quality. Kept separate from the GUI so main.py never touches
requests/JSON directly.
"""

import requests
from datetime import datetime
import config


def _check_response(response):
    if response.status_code == 404:
        raise ValueError("City not found. Please check the city name.")
    if response.status_code == 401:
        raise ValueError("API key not configured.\nPlease check your .env file.")
    if response.status_code != 200:
        raise ValueError("Weather service is currently unavailable.\nPlease try again later.")


def _get(url, params):
    if not config.API_KEY:
        raise ValueError("API key not configured.\nPlease check your .env file.")
    try:
        response = requests.get(url, params=params, timeout=10)
    except requests.exceptions.ConnectionError:
        raise ValueError("Unable to connect to the weather API.\nPlease check your internet connection.")
    except requests.exceptions.Timeout:
        raise ValueError("The weather service took too long to respond.\nPlease try again.")
    _check_response(response)
    return response.json()


def get_weather(city):
    """Fetches current weather for a city and returns a clean dictionary."""
    data = _get(config.BASE_URL, {"q": city, "appid": config.API_KEY, "units": "metric"})

    weather_info = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "city": data["name"],
        "country": data["sys"]["country"],
        "temperature": data["main"]["temp"],
        "feels_like": data["main"]["feels_like"],
        "humidity": data["main"]["humidity"],
        "pressure": data["main"]["pressure"],
        "wind_speed": data["wind"]["speed"],
        "wind_deg": data["wind"].get("deg", 0),
        "weather_condition": data["weather"][0]["main"],
        "weather_description": data["weather"][0]["description"].title(),
        "icon_code": data["weather"][0]["icon"],
        "visibility": data.get("visibility", "N/A"),
        "clouds": data.get("clouds", {}).get("all", 0),
        "lat": data["coord"]["lat"],
        "lon": data["coord"]["lon"],
        "sunrise": data["sys"]["sunrise"],
        "sunset": data["sys"]["sunset"],
        "dt": data["dt"],
        "timezone_offset": data.get("timezone", 0),
    }
    return weather_info


def get_forecast(lat, lon):
    """Fetches the free 5-day / 3-hour forecast for a coordinate."""
    data = _get(config.FORECAST_URL, {"lat": lat, "lon": lon, "appid": config.API_KEY, "units": "metric"})
    return data["list"]  # list of 3-hour forecast entries


def get_air_quality(lat, lon):
    """Fetches current air pollution data for a coordinate."""
    data = _get(config.AIR_POLLUTION_URL, {"lat": lat, "lon": lon, "appid": config.API_KEY})
    entry = data["list"][0]
    return {
        "owm_aqi": entry["main"]["aqi"],     # OpenWeather's own 1(Good)-5(Very Poor) scale
        "components": entry["components"],   # pm2_5, pm10, o3, co, no2, so2, nh3
    }
