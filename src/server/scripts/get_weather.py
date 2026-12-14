import sys
from pathlib import Path
from typing import Protocol

import openmeteo_requests
import pandas as pd
import requests_cache
from retry_requests import retry

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.weather_utils.openmeteo_config import (
    BASE_PARAMS,
    CURRENT_REQ,
    DAILY_REQ,
    FORECAST_URL,
    HISTORY_REQ,
    HISTORY_URL,
    HOURLY_REQ,
)
from utils.weather_utils.weather_api_utils import _process_history


class _WeatherResponse(Protocol):
    def Latitude(self) -> float: ...
    def Longitude(self) -> float: ...
    def Timezone(self) -> bytes: ...
    def UtcOffsetSeconds(self) -> int: ...


cache_session = requests_cache.CachedSession(
    backend="memory",
    expire_after=3600,
)
retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
openmeteo = openmeteo_requests.Client(session=retry_session)


def _json_number(value: float) -> float | None:
    return None if pd.isna(value) else float(value)


def _location(response: _WeatherResponse) -> dict[str, object]:
    return {
        "latitude": response.Latitude(),
        "longitude": response.Longitude(),
        "timezone": response.Timezone().decode(),
        "utc_offset_seconds": response.UtcOffsetSeconds(),
    }


def get_hourly_weather() -> dict[str, object]:
    responses = openmeteo.weather_api(
        FORECAST_URL, params={**BASE_PARAMS, "hourly": HOURLY_REQ}
    )
    response = responses[0]
    hourly = response.Hourly()
    hourly_data = {
        variable: [
            _json_number(value) for value in hourly.Variables(index).ValuesAsNumpy()
        ]
        for index, variable in enumerate(HOURLY_REQ)
    }

    return {
        **_location(response),
        "hourly": {
            "time": [
                int(timestamp)
                for timestamp in range(
                    hourly.Time(), hourly.TimeEnd(), hourly.Interval()
                )
            ],
            **hourly_data,
        },
    }


def get_daily_weather() -> dict[str, object]:
    responses = openmeteo.weather_api(
        FORECAST_URL, params={**BASE_PARAMS, "daily": DAILY_REQ}
    )
    response = responses[0]
    daily = response.Daily()
    daily_data = {
        variable: [
            _json_number(value) for value in daily.Variables(index).ValuesAsNumpy()
        ]
        for index, variable in enumerate(DAILY_REQ)
    }

    return {
        **_location(response),
        "daily": {
            "time": [
                int(timestamp)
                for timestamp in range(
                    daily.Time(), daily.TimeEnd(), daily.Interval()
                )
            ],
            **daily_data,
        },
    }


def get_historical_weather() -> pd.DataFrame:
    params = {
        **BASE_PARAMS,
        "start_date": "2023-01-01",
        "end_date": "2026-06-01",
        "hourly": HISTORY_REQ,
    }
    responses = openmeteo.weather_api(HISTORY_URL, params=params)
    return _process_history(responses[0])


def get_current_weather() -> dict[str, object]:
    responses = openmeteo.weather_api(
        FORECAST_URL, params={**BASE_PARAMS, "current": CURRENT_REQ}
    )
    response = responses[0]
    current = response.Current()
    current_data = {
        variable: _json_number(current.Variables(index).Value())
        for index, variable in enumerate(CURRENT_REQ)
    }

    return {
        **_location(response),
        "current": {
            "time": current.Time(),
            **current_data,
        },
    }


def get_current_weather_mapped() -> pd.DataFrame:
    """Return current weather as one row with the historical model's feature names."""
    current_data = get_current_weather()["current"]

    frame = pd.DataFrame(
        [
            {
                "apparent_temperature_min": current_data["apparent_temperature"],
                "apparent_temperature_max": current_data["apparent_temperature"],
                "temperature_2m_min": current_data["temperature_2m"],
                "temperature_2m_max": current_data["temperature_2m"],
                "weather_code": current_data["weather_code"],
                "wind_speed_10m_max": current_data["wind_speed_10m"],
                "wind_gusts_10m_max": current_data["wind_gusts_10m"],
                "precipitation_sum": current_data["precipitation"],
                "rain_sum": current_data["rain"],
                "snowfall_sum": current_data["snowfall"],
            }
        ]
    )
    if frame.isna().any().any():
        raise ValueError("Current weather data is incomplete for model prediction")
    return frame
