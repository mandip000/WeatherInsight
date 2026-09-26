"""
data_manager.py
-----------------
Handles everything to do with storing and retrieving weather data
using Pandas. This is the only file that talks directly to the CSV
files, so if we ever needed to switch to a database, this is the
only file we'd need to change.
"""

import os
import pandas as pd
import config

# The exact set of columns we store for every weather record.
COLUMNS = [
    "timestamp", "city", "country", "temperature", "feels_like",
    "humidity", "pressure", "wind_speed", "weather_condition",
]


def save_weather_data(weather_info):
    """Appends one new weather record to weather_data.csv."""
    new_row = {col: weather_info.get(col) for col in COLUMNS}
    new_df = pd.DataFrame([new_row])

    file_exists = os.path.exists(config.DATA_FILE)
    new_df.to_csv(
        config.DATA_FILE,
        mode="a" if file_exists else "w",
        header=not file_exists,
        index=False,
    )

    # Keep the Power BI export in sync every time we save new data.
    export_powerbi_data()


def load_weather_data():
    """
    Loads all stored weather data and cleans it before returning.
    Returns an empty DataFrame (with the right columns) if no data
    has been collected yet.
    """
    if not os.path.exists(config.DATA_FILE):
        return pd.DataFrame(columns=COLUMNS)

    df = pd.read_csv(config.DATA_FILE)
    return clean_weather_data(df)


def clean_weather_data(df):
    """
    Basic Pandas data cleaning steps, explained:

    1. drop_duplicates()  -> removes exact duplicate rows.
    2. to_numeric()       -> makes sure number columns are actually
                              numbers, not text (invalid values become NaN).
    3. dropna()           -> removes rows missing essential fields.
    4. to_datetime()      -> converts the timestamp text into a real
                              datetime object so we can plot/sort by it.
    5. sort_values()      -> puts records in chronological order.
    """
    if df.empty:
        return df

    df = df.drop_duplicates()

    numeric_cols = ["temperature", "feels_like", "humidity", "pressure", "wind_speed"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["timestamp", "city", "temperature"])

    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df = df.dropna(subset=["timestamp"])

    df = df.sort_values("timestamp").reset_index(drop=True)
    return df


def get_city_history(city):
    """Returns only the cleaned records that match the given city."""
    df = load_weather_data()
    if df.empty:
        return df
    return df[df["city"].str.lower() == city.lower()].reset_index(drop=True)


def get_recent_records(n=5):
    """Returns the most recent N records across ALL cities (newest first)."""
    df = load_weather_data()
    if df.empty:
        return df
    return df.tail(n).iloc[::-1].reset_index(drop=True)


def calculate_dew_point(temp_c, humidity_pct):
    """
    Estimates dew point using the Magnus formula — a well-known
    approximation relating temperature and humidity to the temperature
    at which dew would start forming.
    """
    import math
    a, b = 17.27, 237.7
    alpha = ((a * temp_c) / (b + temp_c)) + math.log(max(humidity_pct, 1) / 100.0)
    return (b * alpha) / (a - alpha)


def export_powerbi_data():
    """
    Writes a clean, renamed CSV (powerbi_weather_data.csv) that is
    ready to be imported straight into Power BI.
    """
    df = load_weather_data()
    if df.empty:
        return

    powerbi_df = pd.DataFrame()
    powerbi_df["Date"] = df["timestamp"].dt.date
    powerbi_df["Time"] = df["timestamp"].dt.time
    powerbi_df["City"] = df["city"]
    powerbi_df["Country"] = df["country"]
    powerbi_df["Temperature"] = df["temperature"]
    powerbi_df["Feels Like"] = df["feels_like"]
    powerbi_df["Humidity"] = df["humidity"]
    powerbi_df["Pressure"] = df["pressure"]
    powerbi_df["Wind Speed"] = df["wind_speed"]
    powerbi_df["Weather Condition"] = df["weather_condition"]

    powerbi_df.to_csv(config.POWERBI_FILE, index=False)
