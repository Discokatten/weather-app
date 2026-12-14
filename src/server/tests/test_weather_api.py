import logging

import pandas as pd
import pytest
from requests_cache.backends.base import DictStorage

import server
from scripts import get_weather


def test_weather_cache_uses_process_memory():
    assert isinstance(get_weather.cache_session.cache.responses, DictStorage)


@pytest.mark.parametrize(
    ("path", "getter", "payload"),
    [
        (
            "/api/weather/current",
            "get_current_weather",
            {"current": {"temperature_2m": 12.5}},
        ),
        (
            "/api/weather/hourly",
            "get_hourly_weather",
            {"hourly": {"temperature_2m": [12.5]}},
        ),
        (
            "/api/weather/daily",
            "get_daily_weather",
            {"daily": {"temperature_2m_mean": [12.5]}},
        ),
    ],
)
def test_weather_endpoints_return_getter_payload(client, monkeypatch, path, getter, payload):
    monkeypatch.setattr(server, getter, lambda: payload)

    response = client.get(path)

    assert response.status_code == 200
    assert response.json == payload


def test_weather_endpoint_hides_upstream_error_and_logs_it(client, monkeypatch, caplog):
    def fail_to_fetch():
        raise RuntimeError("upstream response contains internal details")

    monkeypatch.setattr(server, "get_current_weather", fail_to_fetch)

    response = client.get("/api/weather/current")

    assert response.status_code == 502
    assert response.json == {"error": "Weather data is temporarily unavailable"}
    assert "upstream response contains internal details" in caplog.text
    assert "upstream response contains internal details" not in response.get_data(
        as_text=True
    )


def test_request_logs_route_and_status_without_query_values(
    client, monkeypatch, caplog
):
    monkeypatch.setattr(
        server, "get_current_weather", lambda: {"current": {"temperature_2m": 12}}
    )

    with caplog.at_level(logging.INFO, logger="server"):
        response = client.get(
            "/api/weather/current?token=must-not-be-logged"
        )

    assert response.status_code == 200
    assert "HTTP GET /api/weather/current 200" in caplog.text
    assert "must-not-be-logged" not in caplog.text


def test_invalid_clothing_update_does_not_log_request_body(
    client, monkeypatch, caplog, capsys
):
    private_value = "forged-user-value"
    monkeypatch.setattr(server, "validate_item", lambda body: ["invalid"])

    with caplog.at_level(logging.INFO, logger="server"):
        response = client.put(
            "/api/clothes/1",
            json={"name": private_value},
        )

    assert response.status_code == 422
    assert private_value not in caplog.text
    assert private_value not in capsys.readouterr().out


def test_get_current_weather_mapped_returns_model_input_frame(monkeypatch):
    current = {
        "apparent_temperature": 11.0,
        "temperature_2m": 12.0,
        "weather_code": 3.0,
        "wind_speed_10m": 4.0,
        "wind_gusts_10m": 6.0,
        "precipitation": 0.0,
        "rain": 0.0,
        "snowfall": 0.0,
    }
    monkeypatch.setattr(
        get_weather, "get_current_weather", lambda: {"current": current}
    )

    frame = get_weather.get_current_weather_mapped()

    assert isinstance(frame, pd.DataFrame)
    assert frame.shape == (1, 10)
    assert frame.loc[0, "temperature_2m_min"] == 12.0
    assert "time" not in frame.columns


def test_get_current_weather_mapped_rejects_incomplete_data(monkeypatch):
    current = {
        "apparent_temperature": 11.0,
        "temperature_2m": None,
        "weather_code": 3.0,
        "wind_speed_10m": 4.0,
        "wind_gusts_10m": 6.0,
        "precipitation": 0.0,
        "rain": 0.0,
        "snowfall": 0.0,
    }
    monkeypatch.setattr(
        get_weather,
        "get_current_weather",
        lambda: {"current": current},
    )

    with pytest.raises(ValueError, match="incomplete"):
        get_weather.get_current_weather_mapped()


def test_non_finite_weather_value_becomes_json_null():
    assert get_weather._json_number(float("nan")) is None
