from unittest.mock import Mock

import requests
import pytest

import server
from utils import auth


def configure_supabase(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", "publishable-test-key")


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/health"),
        ("POST", "/api/clothes"),
        ("PUT", "/api/clothes/1"),
        ("DELETE", "/api/clothes/1"),
        ("GET", "/api/profile"),
        ("GET", "/api/profile/1"),
        ("POST", "/api/profile"),
        ("PUT", "/api/profile/1"),
        ("DELETE", "/api/profile/1"),
    ],
)
def test_protected_routes_reject_missing_bearer_token(
    client, monkeypatch, method, path
):
    verify_token = Mock()
    monkeypatch.setattr(auth.requests, "get", verify_token)

    response = client.open(
        path,
        method=method,
        json={"name": "Test"},
        headers={"Authorization": ""},
    )

    assert response.status_code == 401
    verify_token.assert_not_called()


def test_liveness_endpoint_is_public_and_minimal(client):
    response = client.get("/healthz", headers={"Authorization": ""})

    assert response.status_code == 200
    assert response.json == {"status": "ok"}


def test_profile_route_accepts_a_verified_bearer_token(
    client, monkeypatch
):
    configure_supabase(monkeypatch)
    verify_response = Mock(status_code=200)
    verify_response.json.return_value = {
        "id": "00000000-0000-0000-0000-000000000002"
    }
    verify_token = Mock(return_value=verify_response)
    monkeypatch.setattr(auth.requests, "get", verify_token)
    get_current_profile = Mock(return_value=None)
    monkeypatch.setattr(server, "get_current_profile", get_current_profile)

    response = client.get(
        "/api/profile",
        headers={"Authorization": "Bearer valid-test-token"},
    )

    assert response.status_code == 200
    assert response.json == {"user": None}
    get_current_profile.assert_called_once_with(
        "00000000-0000-0000-0000-000000000002"
    )
    verify_token.assert_called_once_with(
        "https://example.supabase.co/auth/v1/user",
        headers={
            "apikey": "publishable-test-key",
            "Authorization": "Bearer valid-test-token",
        },
        timeout=5,
        allow_redirects=False,
    )


def test_create_profile_uses_verified_user_id_and_server_family(
    client, monkeypatch, mocker
):
    configure_supabase(monkeypatch)
    verified_user = Mock(status_code=200)
    verified_user.json.return_value = {
        "id": "00000000-0000-0000-0000-000000000002"
    }
    monkeypatch.setattr(auth.requests, "get", Mock(return_value=verified_user))
    create_profile = mocker.patch(
        "server.create_profile",
        return_value={
            "id": 7,
            "name": "Nora",
            "family_id": "00000000-0000-0000-0000-000000000001",
            "user_id": "00000000-0000-0000-0000-000000000002",
        },
    )

    response = client.post(
        "/api/profile",
        json={"name": " Nora ", "family_id": "client-cannot-select-this"},
    )

    assert response.status_code == 201
    assert response.json["user"]["name"] == "Nora"
    create_profile.assert_called_once_with(
        "Nora",
        "00000000-0000-0000-0000-000000000002",
    )


def test_family_overview_returns_members_and_only_that_family_clothes(
    client, monkeypatch, mocker
):
    configure_supabase(monkeypatch)
    family_id = "00000000-0000-0000-0000-000000000001"
    members = [{"user_id": "member-id", "name": "Nora"}]
    clothes = [{"id": 3, "name": "Rain coat", "family_id": family_id}]
    list_members = mocker.patch(
        "server.list_family_members",
        return_value=members,
    )
    list_clothes = mocker.patch(
        "server.get_all_clothing",
        return_value=clothes,
    )
    mocker.patch("server.get_family_member_role", return_value="member")

    response = client.get(f"/api/families/{family_id}/overview")

    assert response.status_code == 200
    assert response.json == {"members": members, "clothes": clothes}
    list_members.assert_called_once_with(family_id)
    list_clothes.assert_called_once_with(family_id=family_id)


@pytest.mark.parametrize(
    ("method", "path", "payload"),
    [
        (
            "GET",
            "/api/families/00000000-0000-0000-0000-000000000001/members",
            None,
        ),
        (
            "GET",
            "/api/families/00000000-0000-0000-0000-000000000001/overview",
            None,
        ),
        (
            "GET",
            "/api/families/00000000-0000-0000-0000-000000000001/activity",
            None,
        ),
        (
            "POST",
            "/api/families/00000000-0000-0000-0000-000000000001/invites",
            {"email": "invite@example.com"},
        ),
        (
            "PATCH",
            "/api/families/00000000-0000-0000-0000-000000000001/members/"
            "00000000-0000-0000-0000-000000000003",
            {"role": "member"},
        ),
    ],
)
def test_family_routes_reject_non_members(
    client, mocker, method, path, payload
):
    mocker.patch("server.get_family_member_role", return_value=None)

    response = client.open(path, method=method, json=payload)

    assert response.status_code == 404
    assert response.json == {"error": "Family not found"}


@pytest.mark.parametrize(
    ("method", "path", "payload", "operation"),
    [
        (
            "POST",
            "/api/families/00000000-0000-0000-0000-000000000001/invites",
            {"email": "invite@example.com"},
            "server.create_family_invite",
        ),
        (
            "PATCH",
            "/api/families/00000000-0000-0000-0000-000000000001/members/"
            "00000000-0000-0000-0000-000000000003",
            {"role": "admin"},
            "server.set_family_member_role",
        ),
    ],
)
def test_family_admin_routes_reject_regular_members(
    client, mocker, method, path, payload, operation
):
    mocker.patch("server.get_family_member_role", return_value="member")
    protected_operation = mocker.patch(operation)

    response = client.open(path, method=method, json=payload)

    assert response.status_code == 403
    assert response.json == {"error": "Admin role required"}
    protected_operation.assert_not_called()


def test_cors_allows_local_frontend_but_not_untrusted_origins(
    client, monkeypatch
):
    monkeypatch.setattr(server, "get_current_weather", lambda: {})

    allowed = client.get(
        "/api/weather/current",
        headers={"Origin": "http://localhost:3000"},
    )
    denied = client.get(
        "/api/weather/current",
        headers={"Origin": "https://attacker.example"},
    )

    assert allowed.headers["Access-Control-Allow-Origin"] == (
        "http://localhost:3000"
    )
    assert "Access-Control-Allow-Origin" not in denied.headers


def test_profile_route_rejects_an_invalid_token(client, monkeypatch):
    configure_supabase(monkeypatch)
    monkeypatch.setattr(
        auth.requests, "get", Mock(return_value=Mock(status_code=401))
    )

    response = client.get(
        "/api/profile",
        headers={"Authorization": "Bearer invalid-test-token"},
    )

    assert response.status_code == 401


def test_profile_route_returns_service_unavailable_when_supabase_is_unreachable(
    client, monkeypatch
):
    configure_supabase(monkeypatch)
    verify_token = Mock(side_effect=requests.ConnectionError("unavailable"))
    monkeypatch.setattr(auth.requests, "get", verify_token)

    response = client.get(
        "/api/profile",
        headers={"Authorization": "Bearer valid-test-token"},
    )

    assert response.status_code == 503


def test_clothes_reads_remain_public(client, monkeypatch):
    monkeypatch.setattr(
        server,
        "get_clothing_by_id",
        lambda item_id: {"id": item_id, "name": "Test"},
    )

    collection_response = client.get(
        "/api/clothes",
        headers={"Authorization": ""},
    )
    item_response = client.get(
        "/api/clothes/1",
        headers={"Authorization": ""},
    )

    assert collection_response.status_code == 200
    assert item_response.status_code == 200


def test_clothes_reads_forward_optional_bearer_token(
    client, monkeypatch, mocker
):
    from scripts.clothes_api import get_all_clothing

    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", "publishable-test-key")
    monkeypatch.setattr(server, "get_all_clothing", get_all_clothing)
    response = mocker.Mock(ok=True, content=b"[]")
    response.json.return_value = []
    send = mocker.patch(
        "utils.supabase_api.requests.request",
        return_value=response,
    )

    result = client.get(
        "/api/clothes",
        headers={"Authorization": "Bearer family-user-token"},
    )

    assert result.status_code == 200
    assert send.call_args.kwargs["headers"]["Authorization"] == (
        "Bearer family-user-token"
    )


@pytest.mark.parametrize(
    ("path", "getter"),
    [
        ("/api/weather/current", "get_current_weather"),
        ("/api/weather/hourly", "get_hourly_weather"),
        ("/api/weather/daily", "get_daily_weather"),
    ],
)
def test_weather_routes_remain_public(client, monkeypatch, path, getter):
    monkeypatch.setattr(server, getter, lambda: {"weather": "clear"})

    response = client.get(path, headers={"Authorization": ""})

    assert response.status_code == 200
    assert response.json == {"weather": "clear"}
