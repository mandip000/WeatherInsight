# WeatherInsight — Weather Data Analysis & Prediction System

Streamlit web deployment of the original WeatherInsight desktop project.

## Features
- Live weather conditions from OpenWeatherMap
- Five-day forecast
- Air-quality summary and PM2.5-based US AQI estimate
- Historical observations and CSV download
- Temperature, humidity and condition visualizations
- Linear Regression demonstration with MAE evaluation
- Power BI CSV export

## Run locally
1. Install Python 3.12.
2. Create and activate a virtual environment.
3. Install dependencies: `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and add your OpenWeatherMap API key.
5. Start the app: `streamlit run main.py`

## Deploy on Streamlit Community Cloud
1. Upload the contents of this folder to the root of your `mandip000/WeatherInsight` GitHub repository.
2. In Streamlit Community Cloud, select that repository, branch `main`, and main file path `main.py`.
3. In Advanced settings, choose Python 3.12 if the option is shown.
4. Open the app's **Settings → Secrets** and add:

```toml
API_KEY = "your_actual_openweathermap_api_key"
```

5. Save the secret and reboot/redeploy the app.

**Important:** Never upload `.env`, API keys, or your local `venv` folder to GitHub. This prepared package excludes the uploaded `.env` and `venv`.

## Data persistence note
The app writes `weather_data.csv` and `powerbi_weather_data.csv` while it runs. Streamlit Community Cloud's local filesystem is not guaranteed to persist across restarts or rebuilds. Download the history CSV from the History page if you need a copy.

## Model limitation
The Linear Regression model uses observation order as its input feature. It is a learning demonstration, not a scientifically reliable weather forecast.
