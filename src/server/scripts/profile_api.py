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


class ProfileConflictError(Exception):
    pass


def get_current_profile(user_id: str) -> dict[str, Any] | None:
    rows = request_table(
        "profile",
        "GET",
        params={
            "select": "*",
            "user_id": f"eq.{UUID(user_id)}",
            "limit": "2",
        },
    )
    if len(rows) > 1:
        raise RuntimeError("More than one profile exists for this account")
    return _row_to_dict(rows[0]) if rows else None


def get_single_profile(profile_id: int, user_id: str) -> dict[str, Any] | None:
    rows = request_table(
        "profile",
        "GET",
        params={
            "select": "*",
            "pk": f"eq.{profile_id}",
            "user_id": f"eq.{UUID(user_id)}",
            "limit": "1",
        },
    )
    return _row_to_dict(rows[0]) if rows else None


def create_profile(name: str, user_id: str) -> dict[str, Any]:
    if get_current_profile(user_id):
        raise ProfileConflictError("This account already has a profile")

    family_ids = request_table("rpc/get_my_family_ids", "POST", payload={})
    if not isinstance(family_ids, list) or any(
        not isinstance(family_id, str) for family_id in family_ids
    ):
        raise RuntimeError("Supabase did not return the account's family IDs")
    if len(family_ids) > 1:
        raise ProfileConflictError(
            "The account cannot belong to multiple families"
        )

    family_id = None
    if family_ids:
        try:
            family_id = UUID(family_ids[0])
        except ValueError as error:
            raise RuntimeError("Supabase returned an invalid family ID") from error

    payload: PublicProfileInsert = {
        "name": name,
        "family_id": family_id,
        "user_id": UUID(user_id),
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
    if not rows:
        raise RuntimeError("Supabase did not return the created profile")
    return _row_to_dict(rows[0])


def update_profile(
    profile_id: int,
    name: str,
    user_id: str,
) -> dict[str, Any] | None:
    payload: PublicProfileUpdate = {"name": name}
    rows = request_table(
        "profile",
        "PATCH",
        params={
            "pk": f"eq.{profile_id}",
            "user_id": f"eq.{UUID(user_id)}",
            "select": "*",
        },
        payload=_PROFILE_UPDATE_ADAPTER.dump_python(
            _PROFILE_UPDATE_ADAPTER.validate_python(payload),
            mode="json",
        ),
        prefer="return=representation",
    )
    return _row_to_dict(rows[0]) if rows else None


def delete_profile(profile_id: int, user_id: str) -> bool:
    rows = request_table(
        "profile",
        "DELETE",
        params={
            "pk": f"eq.{profile_id}",
            "user_id": f"eq.{UUID(user_id)}",
            "select": "pk",
        },
        prefer="return=representation",
    )
    return bool(rows)


def _row_to_dict(row: dict[str, Any]) -> dict[str, Any]:
    profile = PublicProfile.model_validate(row).model_dump(mode="json")
    profile["id"] = profile.pop("pk")
    return profile
