import pytest
import requests

from utils.supabase_api import SupabaseApiError, request_table


def test_request_table_uses_supabase_data_api_and_publishable_key(
    app, monkeypatch, mocker
):
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", "publishable-test-key")
    response = mocker.Mock(ok=True, content=b"[]")
    response.json.return_value = []
    send = mocker.patch("utils.supabase_api.requests.request", return_value=response)

    with app.test_request_context("/api/clothes"):
        assert request_table("clothing", "GET", params={"select": "*"}) == []

    send.assert_called_once_with(
        "GET",
        "https://example.supabase.co/rest/v1/clothing",
        headers={
            "apikey": "publishable-test-key",
            "Accept": "application/json",
        },
        params={"select": "*"},
        json=None,
        timeout=5,
        allow_redirects=False,
    )


def test_request_table_forwards_verified_user_token(app, monkeypatch, mocker):
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", "publishable-test-key")
    response = mocker.Mock(ok=True, content=b"[]")
    response.json.return_value = []
    send = mocker.patch("utils.supabase_api.requests.request", return_value=response)

    with app.test_request_context("/api/clothes"):
        from flask import g

        g.supabase_access_token = "user-access-token"
        request_table("clothing", "POST", payload={"name": "Coat"})

    assert send.call_args.kwargs["headers"]["Authorization"] == (
        "Bearer user-access-token"
    )


def test_create_clothing_writes_record_and_tags_via_rest_api(
    app, monkeypatch, mocker
):
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", "publishable-test-key")
    from flask import g
    from scripts.clothes_api import create_clothing

    responses = [
        mocker.Mock(ok=True, content=b'[{"pk":42}]'),
        mocker.Mock(ok=True, content=b""),
        mocker.Mock(ok=True, content=b""),
        mocker.Mock(ok=True, content=b""),
        mocker.Mock(ok=True, content=b""),
    ]
    responses[0].json.return_value = [{"pk": 42}]
    send = mocker.patch(
        "utils.supabase_api.requests.request",
        side_effect=responses,
    )
    item = {
        "name": "Rain coat",
        "type": "jacket",
        "layer": "shell",
        "warmth": 3,
        "size": "M",
        "size_system": "alpha",
        "family_id": "00000000-0000-0000-0000-000000000001",
        "season": ["autumn"],
        "weather": ["rain"],
    }

    with app.test_request_context("/api/clothes"):
        g.supabase_access_token = "user-access-token"
        assert create_clothing(item) == 42

    assert send.call_count == 5
    assert send.call_args_list[0].args[:2] == (
        "POST",
        "https://example.supabase.co/rest/v1/clothing",
    )
    assert send.call_args_list[0].kwargs["json"] == {
        "name": "Rain coat",
        "type": "jacket",
        "layer": "shell",
        "warmth": 3,
        "size": "M",
        "size_system": "alpha",
        "family_id": "00000000-0000-0000-0000-000000000001",
    }
    assert send.call_args_list[0].kwargs["headers"]["Authorization"] == (
        "Bearer user-access-token"
    )


def test_get_clothing_returns_tag_arrays_from_supabase_api(
    app, monkeypatch, mocker
):
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", "publishable-test-key")
    response = mocker.Mock(
        ok=True,
        content=(
            b'[{"pk":42,"name":"Rain coat","type":"jacket","layer":"shell",'
            b'"warmth":3,"size":"M","size_system":"alpha",'
            b'"clothing_season":[{"season":"autumn"}],'
            b'"clothing_weather":[{"weather":"rain"}]}]'
        ),
    )
    response.json.return_value = [
        {
            "pk": 42,
            "name": "Rain coat",
            "type": "jacket",
            "layer": "shell",
            "warmth": 3,
            "size": "M",
            "size_system": "alpha",
            "clothing_season": [{"season": "autumn"}],
            "clothing_weather": [{"weather": "rain"}],
        }
    ]
    mocker.patch("utils.supabase_api.requests.request", return_value=response)

    from scripts.clothes_api import get_clothing_by_id

    with app.test_request_context("/api/clothes/42"):
        assert get_clothing_by_id(42) == {
            "id": 42,
            "name": "Rain coat",
            "type": "jacket",
            "layer": "shell",
            "warmth": 3,
            "size": "M",
            "size_system": "alpha",
            "season": ["autumn"],
            "weather": ["rain"],
        }


def test_request_table_reports_missing_supabase_configuration(app, monkeypatch):
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("NEXT_PUBLIC_SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_PUBLISHABLE_KEY", raising=False)
    monkeypatch.delenv("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY", raising=False)

    with app.app_context(), pytest.raises(SupabaseApiError) as error:
        request_table("clothing", "GET")

    assert error.value.status_code == 503


def test_request_table_maps_connection_failures_to_service_unavailable(
    app, monkeypatch, mocker
):
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", "publishable-test-key")
    mocker.patch(
        "utils.supabase_api.requests.request",
        side_effect=requests.ConnectionError("offline"),
    )

    with app.app_context(), pytest.raises(SupabaseApiError) as error:
        request_table("clothing", "GET")

    assert error.value.status_code == 503
