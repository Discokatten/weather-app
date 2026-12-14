from pathlib import Path

# Directory paths
BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"

# API Endpoints
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
HISTORY_URL = "https://archive-api.open-meteo.com/v1/archive"

# Base parameters shared across requests
BASE_PARAMS = {
    "latitude": 59.3294,
    "longitude": 18.0687,
    "timezone": "Europe/Stockholm",
    "wind_speed_unit": "ms",
}

# Variable lists for requests
CURRENT_REQ = [
    "apparent_temperature",
    "temperature_2m",
    "weather_code",
    "precipitation",
    "rain",
    "snowfall",
    "wind_speed_10m",
    "wind_gusts_10m",
    "relative_humidity_2m"
]

HISTORY_REQ = [
    "apparent_temperature",
    "temperature_2m",
    "weather_code",
    "precipitation",
    "rain",
    "snowfall",
    "wind_speed_10m",
    "wind_gusts_10m",
    "is_day",
]

HOURLY_REQ = [
    "apparent_temperature",
    "temperature_2m",
    "weather_code",
    "snowfall",
    "rain",
    "wind_speed_10m",
]

DAILY_REQ = [
    "temperature_2m_mean",
    "weather_code",
    "precipitation_probability_max",
    "precipitation_hours",
    "rain_sum",
    "snowfall_sum",
]