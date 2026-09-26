# WeatherInsight — Weather Data Analysis & Prediction System

A Python desktop weather dashboard: real-time weather, 5-day forecast,
air quality, historical trends, and a Linear Regression temperature
predictor — with a sidebar-navigation, card-based UI.

## Features

- **Dashboard**: current weather (real OpenWeatherMap icons), feels
  like / humidity / pressure / wind / visibility / condition, 5-day
  forecast, Air Quality Index (US EPA scale, calculated from PM2.5),
  sunrise/sunset, calculated dew point, wind direction, and a recent
  history feed
- **History**: full searchable table of everything you've collected
- **Visualizations**: temperature trend, humidity trend, and a
  combined temperature-vs-humidity / condition-distribution dashboard
- **ML Predictions**: Linear Regression model with MAE accuracy score
  and an actual-vs-predicted graph
- **Settings**: API key status and file locations at a glance
- **About**: project + tech summary
- Every search is saved to `weather_data.csv` and auto-exported to
  `powerbi_weather_data.csv` for Power BI

## Project Structure

```
WeatherInsight/
├── main.py               # GUI: sidebar + all dashboard pages
├── weather_api.py        # OpenWeatherMap: current weather, forecast, air quality
├── data_manager.py       # Pandas: save/load/clean CSV, dew point calc
├── visualization.py      # Matplotlib graphs (temperature, humidity, analysis, prediction)
├── ml_model.py            # Linear Regression prediction model
├── air_quality.py          # PM2.5 -> US AQI (official EPA breakpoint formula)
├── forecast_manager.py     # Groups 3-hour forecast data into daily summaries
├── icons.py                 # Downloads & caches real OpenWeatherMap icons
├── ui_widgets.py             # Card/sidebar-button/gauge helpers
├── ui_dialogs.py              # Themed pop-up alerts
├── weather_effects.py          # (unused by the new dashboard — kept from an earlier version)
├── config.py                    # Settings + color theme
├── requirements.txt
├── .env / .env.example
├── weather_data.csv / powerbi_weather_data.csv   # created automatically
├── graphs/                                          # saved graph PNGs
└── icon_cache/                                       # cached weather icons
```

## Installation

```
pip install -r requirements.txt
```

## API Setup

1. Get a free key at https://openweathermap.org/api
2. Put it in `.env`:
   ```
   API_KEY=your_actual_key_here
   ```

## Running

```
python main.py
```

Search a city 2+ times for trend graphs, 5+ times for the ML model to train.

## Notes on data sources

- **5-Day Forecast** uses OpenWeatherMap's free forecast endpoint (their
  7-day/One Call forecast requires a paid plan).
- **Air Quality Index** uses OpenWeatherMap's free Air Pollution API,
  converted to the familiar 0-500 US AQI scale using the official EPA
  breakpoint formula for PM2.5.
- **UV Index** isn't included — OpenWeatherMap retired the free UV
  endpoint; it now requires their paid One Call 3.0 plan.
- **Dew Point** is calculated locally with the Magnus formula from
  temperature + humidity (not a raw API field).
