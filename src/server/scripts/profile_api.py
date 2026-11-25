from typing import Any
from uuid import UUID

from pydantic import TypeAdapter

from supabase_types import (
    PublicProfile,
    PublicProfileInsert,
    PublicProfileUpdate,
)

from utils.supabase_api import request_table

_PROFILE_INSERT_ADAPTER = TypeAdapter(PublicProfileInsert)
_PROFILE_UPDATE_ADAPTER = TypeAdapter(PublicProfileUpdate)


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
    payload: PublicProfileInsert = {
        "name": name,
        "family_id": UUID(family_id),
    }
    rows = request_table(
        "profile",
        "POST",
        params={"select": "*"},
        payload=_PROFILE_INSERT_ADAPTER.dump_python(
            _PROFILE_INSERT_ADAPTER.validate_python(payload),
            mode="json",
        ),
        prefer="return=representation",
    )
    return _row_to_dict(rows[0])


def update_profile(profile_id: int, name: str) -> dict[str, Any] | None:
    payload: PublicProfileUpdate = {"name": name}
    rows = request_table(
        "profile",
        "PATCH",
        params={"pk": f"eq.{profile_id}", "select": "*"},
        payload=_PROFILE_UPDATE_ADAPTER.dump_python(
            _PROFILE_UPDATE_ADAPTER.validate_python(payload),
            mode="json",
        ),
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
    profile = PublicProfile.model_validate(row).model_dump(mode="json")
    profile["id"] = profile.pop("pk")
    return profile
