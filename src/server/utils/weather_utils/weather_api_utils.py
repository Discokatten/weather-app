import pandas as pd
from .openmeteo_config import HISTORY_REQ, DATA_DIR

def _process_history(response):
    hourly = response.Hourly()
    hourly_data = {var: hourly.Variables(i).ValuesAsNumpy() for i, var in enumerate(HISTORY_REQ)}
    hourly_data["date"] = pd.date_range(
        start=pd.to_datetime(hourly.Time(), unit="s", utc=True),
        end=pd.to_datetime(hourly.TimeEnd(), unit="s", utc=True),
        freq=pd.Timedelta(seconds=hourly.Interval()),
        inclusive="left",
    ).tz_convert(response.Timezone().decode())

# Filter daytime hours only
    hourly_df = pd.DataFrame(hourly_data)
    daytime_df = hourly_df[hourly_df["is_day"] == 1].copy()
    daytime_df["day"] = daytime_df["date"].dt.date

# Combine to daily min/max/sum
    daily_df = (
        daytime_df.groupby("day")
        .agg(
            apparent_temperature_max=("apparent_temperature", "max"),
            apparent_temperature_min=("apparent_temperature", "min"),
            temperature_2m_max=("temperature_2m", "max"),
            temperature_2m_min=("temperature_2m", "min"),
            wind_speed_10m_max=("wind_speed_10m", "max"),
            wind_gusts_10m_max=("wind_gusts_10m", "max"),
            precipitation_sum=("precipitation", "sum"),
            rain_sum=("rain", "sum"),
            snowfall_sum=("snowfall", "sum"),
            weather_code=("weather_code", "max"),
        )
        .reset_index()
        .rename(columns={"day": "date"})
    )

    daily_df = daily_df.dropna()
    daily_df.to_csv(DATA_DIR / "historical_weather.csv", index=False)
    print("Saved historical weather to data/historical_weather.csv")
    return daily_df
