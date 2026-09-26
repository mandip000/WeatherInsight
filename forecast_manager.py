"""
forecast_manager.py — the free forecast API returns weather every
3 hours for 5 days (40 entries). This groups those into one summary
per calendar day: high temp, low temp, and the icon from roughly
midday (the most representative reading for that day).
"""

from datetime import datetime
from collections import defaultdict


def build_daily_forecast(forecast_list, days=5):
    """Groups 3-hour forecast entries by date and summarizes each day."""
    by_date = defaultdict(list)
    for entry in forecast_list:
        date = datetime.fromtimestamp(entry["dt"]).date()
        by_date[date].append(entry)

    daily = []
    for date, entries in list(by_date.items())[:days]:
        temps = [e["main"]["temp"] for e in entries]

        # Pick the entry closest to midday as the "representative" icon for the day
        midday_entry = min(entries, key=lambda e: abs(datetime.fromtimestamp(e["dt"]).hour - 12))

        daily.append({
            "date": date,
            "day_label": date.strftime("%a"),
            "high": max(temps),
            "low": min(temps),
            "icon_code": midday_entry["weather"][0]["icon"],
            "condition": midday_entry["weather"][0]["main"],
        })

    return daily
