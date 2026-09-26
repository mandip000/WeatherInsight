"""
air_quality.py — converts raw pollutant data into a US-style Air
Quality Index (the familiar 0-500 scale, e.g. "42 Good") using the
official EPA breakpoint formula for PM2.5. This is the same public
formula the US EPA itself uses, applied here to OpenWeatherMap's
PM2.5 reading.
"""

import config

# EPA breakpoints for PM2.5 (µg/m³): (low_conc, high_conc, low_aqi, high_aqi)
_PM25_BREAKPOINTS = [
    (0.0, 12.0, 0, 50),
    (12.1, 35.4, 51, 100),
    (35.5, 55.4, 101, 150),
    (55.5, 150.4, 151, 200),
    (150.5, 250.4, 201, 300),
    (250.5, 350.4, 301, 400),
    (350.5, 500.4, 401, 500),
]

_CATEGORIES = [
    (50, "Good", config.SUCCESS_COLOR),
    (100, "Moderate", config.WARNING_COLOR),
    (150, "Unhealthy (Sensitive)", "#ff8c42"),
    (200, "Unhealthy", config.ALERT_COLOR),
    (300, "Very Unhealthy", "#a259d9"),
    (500, "Hazardous", "#7e0023"),
]


def pm25_to_aqi(pm25):
    """
    Converts a PM2.5 concentration (µg/m³) into a US AQI value using
    linear interpolation between the EPA's official breakpoints.
    """
    pm25 = max(0.0, min(pm25, 500.4))
    for low_c, high_c, low_aqi, high_aqi in _PM25_BREAKPOINTS:
        if low_c <= pm25 <= high_c:
            aqi = ((high_aqi - low_aqi) / (high_c - low_c)) * (pm25 - low_c) + low_aqi
            return round(aqi)
    return 500


def categorize(aqi):
    """Returns (label, color) for a given AQI value."""
    for threshold, label, color in _CATEGORIES:
        if aqi <= threshold:
            return label, color
    return "Hazardous", "#7e0023"


def analyze(components):
    """Takes the raw pollutant dict from the API and returns a summary."""
    pm25 = components.get("pm2_5", 0)
    pm10 = components.get("pm10", 0)
    o3 = components.get("o3", 0)
    aqi = pm25_to_aqi(pm25)
    label, color = categorize(aqi)
    return {"aqi": aqi, "label": label, "color": color, "pm25": pm25, "pm10": pm10, "o3": o3}
