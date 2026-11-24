from typing import Any

from utils.supabase_api import request_table


def get_all_profiles() -> list[dict[str, Any]]:
    rows = request_table(
        "profile",
        "GET",
        params={"select": "*", "order": "pk.asc"},
    )
    return [_row_to_dict(row) for row in rows]


def get_single_profile(profile_id: int) -> dict[str, Any] | None:
    rows = request_table(
        "profile",
        "GET",
        params={"select": "*", "pk": f"eq.{profile_id}", "limit": "1"},
    )
    return _row_to_dict(rows[0]) if rows else None


def create_profile(name: str, family_id: str) -> dict[str, Any]:
    rows = request_table(
        "profile",
        "POST",
        params={"select": "*"},
        payload={"name": name, "family_id": family_id},
        prefer="return=representation",
    )
    return _row_to_dict(rows[0])


def update_profile(profile_id: int, name: str) -> dict[str, Any] | None:
    rows = request_table(
        "profile",
        "PATCH",
        params={"pk": f"eq.{profile_id}", "select": "*"},
        payload={"name": name},
        prefer="return=representation",
    )
    return _row_to_dict(rows[0]) if rows else None


def delete_profile(profile_id: int) -> bool:
    rows = request_table(
        "profile",
        "DELETE",
        params={"pk": f"eq.{profile_id}", "select": "pk"},
        prefer="return=representation",
    )
    return bool(rows)


def _row_to_dict(row: dict[str, Any]) -> dict[str, Any]:
    profile = dict(row)
    profile["id"] = profile.pop("pk")
    return profile
