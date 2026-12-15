import pytest
import requests

from utils.supabase_api import SupabaseApiError, request_table


def test_accept_family_invite_from_link_hashes_token(mocker):
    rpc = mocker.patch(
        "scripts.family_api._rpc",
        return_value="00000000-0000-0000-0000-000000000001",
    )
    from scripts.family_api import accept_family_invite_from_link

    family_id = accept_family_invite_from_link("invite-token")

    assert family_id == "00000000-0000-0000-0000-000000000001"
    rpc.assert_called_once_with(
        "accept_family_invite_from_link",
        {
            "p_token_hash": (
                "f9e3c47d452a8fab2dc56ef07d766534"
                "cb2cd31c5f63de7107412acc65daa5b8"
            ),
        },
    )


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
        side_effect=[
            [],
            [family_id],
            [{
                "pk": 7,
                "name": "Nora",
                "family_id": family_id,
                "user_id": user_id,
            }],
        ],
    )

    from scripts.profile_api import create_profile

    with app.test_request_context("/api/profile"):
        assert create_profile("Nora", user_id) == {
            "id": 7,
            "name": "Nora",
            "family_id": family_id,
            "user_id": user_id,
        }

    assert request_table.call_args_list[1].args == (
        "rpc/get_my_family_ids",
        "POST",
    )
    assert request_table.call_args_list[0].kwargs["params"]["user_id"] == (
        f"eq.{user_id}"
    )
    assert request_table.call_args_list[2].kwargs["payload"] == {
        "name": "Nora",
        "family_id": family_id,
        "user_id": user_id,
    }


def test_create_profile_allows_account_without_a_family(app, mocker):
    user_id = "00000000-0000-0000-0000-000000000002"
    request_table = mocker.patch(
        "scripts.profile_api.request_table",
        side_effect=[
            [],
            [],
            [{
                "pk": 7,
                "name": "Nora",
                "family_id": None,
                "user_id": user_id,
            }],
        ],
    )

    from scripts.profile_api import create_profile

    with app.test_request_context("/api/profile"):
        assert create_profile("Nora", user_id) == {
            "id": 7,
            "name": "Nora",
            "family_id": None,
            "user_id": user_id,
        }

    assert request_table.call_args_list[2].kwargs["payload"] == {
        "name": "Nora",
        "family_id": None,
        "user_id": user_id,
    }


def test_create_profile_rejects_accounts_with_multiple_families(
    app, mocker
):
    family_ids = [
        "00000000-0000-0000-0000-000000000001",
        "00000000-0000-0000-0000-000000000003",
    ]
    request_table = mocker.patch(
        "scripts.profile_api.request_table",
        side_effect=[[], family_ids],
    )

    from scripts.profile_api import ProfileConflictError, create_profile

    with app.test_request_context("/api/profile"), pytest.raises(
        ProfileConflictError,
        match="multiple families",
    ):
        create_profile("Nora", "00000000-0000-0000-0000-000000000002")

    assert request_table.call_count == 2


def test_create_profile_rejects_a_second_profile_for_the_account(app, mocker):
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

    from scripts.profile_api import ProfileConflictError, create_profile

    with app.test_request_context("/api/profile"), pytest.raises(
        ProfileConflictError,
        match="already has a profile",
    ):
        create_profile("Nora Smith", user_id)

    assert request_table.call_count == 1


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
        assert update_profile(7, "Nora Smith", user_id) == {
            "id": 7,
            "name": "Nora Smith",
            "family_id": family_id,
            "user_id": user_id,
        }

    assert request_table.call_args.kwargs["payload"] == {
        "name": "Nora Smith",
    }
    assert request_table.call_args.kwargs["params"]["user_id"] == (
        f"eq.{user_id}"
    )


def test_list_family_members_validates_generated_supabase_row_type(
    app, mocker
):
    family_id = "00000000-0000-0000-0000-000000000001"
    user_id = "00000000-0000-0000-0000-000000000002"
    request_table = mocker.patch(
        "scripts.family_api.request_table",
        side_effect=[
            [{
                "family_id": family_id,
                "user_id": user_id,
                "member_role": "admin",
                "joined_at": "2024-01-01T00:00:00+00:00",
            }],
            [{
                "pk": 7,
                "name": "Nora",
                "family_id": family_id,
                "user_id": user_id,
            }],
        ],
    )

    from scripts.family_api import list_family_members

    with app.test_request_context("/api/families"):
        members = list_family_members(family_id)

    assert members[0]["user_id"] == user_id
    assert members[0]["member_role"] == "admin"
    assert members[0]["name"] == "Nora"
    assert request_table.call_args_list[0].kwargs["params"]["select"] == (
        "family_id,user_id,member_role,joined_at"
    )
    assert request_table.call_args_list[1].kwargs["params"]["family_id"] == (
        f"eq.{family_id}"
    )


def test_get_family_member_role_checks_the_authenticated_user_and_family(
    app, mocker
):
    family_id = "00000000-0000-0000-0000-000000000001"
    user_id = "00000000-0000-0000-0000-000000000002"
    request_table = mocker.patch(
        "scripts.family_api.request_table",
        return_value=[{"member_role": "admin"}],
    )

    from scripts.family_api import get_family_member_role

    with app.test_request_context("/api/families"):
        assert get_family_member_role(family_id, user_id) == "admin"

    assert request_table.call_args.args == ("family_members", "GET")
    assert request_table.call_args.kwargs["params"] == {
        "select": "member_role",
        "family_id": f"eq.{family_id}",
        "user_id": f"eq.{user_id}",
        "limit": "1",
    }


def test_list_families_only_returns_the_authenticated_users_memberships(
    app, mocker
):
    family_id = "00000000-0000-0000-0000-000000000001"
    user_id = "00000000-0000-0000-0000-000000000002"
    request_table = mocker.patch(
        "scripts.family_api.request_table",
        side_effect=[
            [{"family_id": family_id}, {"family_id": family_id}],
            [{
                "id": family_id,
                "name": "Weather family",
                "created_at": "2024-01-01T00:00:00+00:00",
                "created_by": user_id,
            }],
        ],
    )

    from scripts.family_api import list_families

    with app.test_request_context("/api/families"):
        families = list_families(user_id)

    assert families == [{
        "id": family_id,
        "name": "Weather family",
        "created_at": "2024-01-01T00:00:00Z",
    }]
    assert request_table.call_args_list[0].kwargs["params"] == {
        "select": "family_id",
        "user_id": f"eq.{user_id}",
    }
    assert request_table.call_args_list[1].kwargs["params"]["id"] == (
        f"in.({family_id})"
    )


def test_get_all_clothing_can_limit_results_to_one_family(app, mocker):
    family_id = "00000000-0000-0000-0000-000000000001"
    request_table = mocker.patch(
        "scripts.clothes_api.request_table",
        return_value=[],
    )

    from scripts.clothes_api import get_all_clothing

    with app.test_request_context("/api/families"):
        assert get_all_clothing(family_id=family_id) == []

    assert request_table.call_args.kwargs["params"]["family_id"] == (
        f"eq.{family_id}"
    )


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


def test_request_table_logs_supabase_error_code_without_details(
    app, monkeypatch, mocker, caplog
):
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", "publishable-test-key")
    response = mocker.Mock(ok=False, status_code=400)
    response.json.return_value = {
        "code": "42702",
        "message": "column reference is ambiguous",
        "details": "private-value@example.com",
    }
    mocker.patch("utils.supabase_api.requests.request", return_value=response)

    with app.app_context(), pytest.raises(SupabaseApiError):
        request_table("rpc/list_family_join_requests", "POST", payload={})

    assert "42702" in caplog.text
    assert "private-value@example.com" not in caplog.text
