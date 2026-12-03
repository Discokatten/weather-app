from unittest.mock import Mock

import pytest

import server


@pytest.fixture
def app():
    return server.app


@pytest.fixture
def client(monkeypatch, app):
    app.config["TESTING"] = True
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", "publishable-test-key")
    verified_user = Mock(status_code=200)
    verified_user.json.return_value = {
        "id": "00000000-0000-0000-0000-000000000002"
    }
    monkeypatch.setattr(
        "utils.auth.requests.get",
        Mock(return_value=verified_user),
    )

    clothes = []
    profiles = []
    next_clothing_id = 1
    next_profile_id = 1

    def get_all_clothing(
        *, size=None, season=None, weather=None, family_id=None
    ):
        matching = clothes
        if size is not None:
            matching = [item for item in matching if item["size"] == size]
        if season is not None:
            matching = [item for item in matching if season in item["season"]]
        if weather is not None:
            matching = [item for item in matching if weather in item["weather"]]
        if family_id is not None:
            matching = [
                item for item in matching
                if item.get("family_id") == family_id
            ]
        return [dict(item) for item in matching]

    def get_clothing_by_id(clothing_id):
        item = next((item for item in clothes if item["id"] == clothing_id), None)
        return dict(item) if item else None

    def create_clothing(item):
        nonlocal next_clothing_id
        clothing_id = next_clothing_id
        next_clothing_id += 1
        clothes.append({**item, "id": clothing_id})
        return clothing_id

    def update_clothing(item):
        clothing_id = item["pk"]
        for index, existing in enumerate(clothes):
            if existing["id"] == clothing_id:
                clothes[index] = {
                    **{key: value for key, value in item.items() if key != "pk"},
                    "id": clothing_id,
                }
                break
        return clothing_id

    def delete_clothing(clothing_id):
        for index, item in enumerate(clothes):
            if item["id"] == clothing_id:
                del clothes[index]
                return True
        return False

    def get_current_profile(user_id):
        profile = next(
            (row for row in profiles if row["user_id"] == user_id),
            None,
        )
        return dict(profile) if profile else None

    def get_single_profile(profile_id, user_id):
        profile = next(
            (
                row for row in profiles
                if row["id"] == profile_id and row["user_id"] == user_id
            ),
            None,
        )
        return dict(profile) if profile else None

    def create_profile(name, user_id):
        nonlocal next_profile_id
        profile = {
            "id": next_profile_id,
            "name": name,
            "user_id": user_id,
            "family_id": "00000000-0000-0000-0000-000000000001",
        }
        next_profile_id += 1
        profiles.append(profile)
        return dict(profile)

    def update_profile(profile_id, name, user_id):
        profile = get_single_profile(profile_id, user_id)
        if profile:
            profile["name"] = name
            for index, existing in enumerate(profiles):
                if existing["id"] == profile_id:
                    profiles[index] = profile
                    break
        return profile

    def delete_profile(profile_id, user_id):
        for index, profile in enumerate(profiles):
            if profile["id"] == profile_id and profile["user_id"] == user_id:
                del profiles[index]
                return True
        return False

    monkeypatch.setattr(server, "get_all_clothing", get_all_clothing)
    monkeypatch.setattr(server, "get_clothing_by_id", get_clothing_by_id)
    monkeypatch.setattr(server, "create_clothing", create_clothing)
    monkeypatch.setattr(server, "update_clothing", update_clothing)
    monkeypatch.setattr(server, "delete_clothing", delete_clothing)
    monkeypatch.setattr(server, "get_current_profile", get_current_profile)
    monkeypatch.setattr(server, "get_single_profile", get_single_profile)
    monkeypatch.setattr(server, "create_profile", create_profile)
    monkeypatch.setattr(server, "update_profile", update_profile)
    monkeypatch.setattr(server, "delete_profile", delete_profile)

    with app.test_client() as test_client:
        test_client.environ_base["HTTP_AUTHORIZATION"] = "Bearer test-token"
        yield test_client
