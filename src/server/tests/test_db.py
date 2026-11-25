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
            b'"warmth":3,"family_id":null,"size":"M","size_system":"alpha",'
            b'"clothing_season":[{"clothing_pk":42,"season":"autumn"}],'
            b'"clothing_weather":[{"clothing_pk":42,"weather":"rain"}]}]'
        ),
    )
    response.json.return_value = [
        {
            "pk": 42,
            "name": "Rain coat",
            "type": "jacket",
            "layer": "shell",
            "warmth": 3,
            "family_id": None,
            "size": "M",
            "size_system": "alpha",
            "clothing_season": [{"clothing_pk": 42, "season": "autumn"}],
            "clothing_weather": [{"clothing_pk": 42, "weather": "rain"}],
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
            "family_id": None,
            "size": "M",
            "size_system": "alpha",
            "season": ["autumn"],
            "weather": ["rain"],
        }


def test_create_profile_serializes_generated_supabase_insert_type(
    app, mocker
):
    family_id = "00000000-0000-0000-0000-000000000001"
    user_id = "00000000-0000-0000-0000-000000000002"
    request_table = mocker.patch(
        "scripts.profile_api.request_table",
        return_value=[
            {
                "pk": 7,
                "name": "Nora",
                "family_id": family_id,
                "user_id": user_id,
            }
        ],
    )

    from scripts.profile_api import create_profile

    with app.test_request_context("/api/profile"):
        assert create_profile("Nora", family_id) == {
            "id": 7,
            "name": "Nora",
            "family_id": family_id,
            "user_id": user_id,
        }

    assert request_table.call_args.kwargs["payload"] == {
        "name": "Nora",
        "family_id": family_id,
    }


def test_update_profile_serializes_generated_supabase_update_type(app, mocker):
    family_id = "00000000-0000-0000-0000-000000000001"
    user_id = "00000000-0000-0000-0000-000000000002"
    request_table = mocker.patch(
        "scripts.profile_api.request_table",
        return_value=[
            {
                "pk": 7,
                "name": "Nora Smith",
                "family_id": family_id,
                "user_id": user_id,
            }
        ],
    )

    from scripts.profile_api import update_profile

    with app.test_request_context("/api/profile/7"):
        assert update_profile(7, "Nora Smith") == {
            "id": 7,
            "name": "Nora Smith",
            "family_id": family_id,
            "user_id": user_id,
        }

    assert request_table.call_args.kwargs["payload"] == {
        "name": "Nora Smith",
    }


def test_list_family_members_validates_generated_supabase_row_type(
    app, mocker
):
    family_id = "00000000-0000-0000-0000-000000000001"
    user_id = "00000000-0000-0000-0000-000000000002"
    request_table = mocker.patch(
        "scripts.family_api.request_table",
        return_value=[
            {
                "family_id": family_id,
                "user_id": user_id,
                "member_role": "admin",
                "joined_at": "2024-01-01T00:00:00+00:00",
            }
        ],
    )

    from scripts.family_api import list_family_members

    with app.test_request_context("/api/families"):
        members = list_family_members(family_id)

    assert members[0]["user_id"] == user_id
    assert members[0]["member_role"] == "admin"
    assert "family_id" in request_table.call_args.kwargs["params"]["select"]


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
