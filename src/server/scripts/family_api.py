import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import UUID

from supabase_types import (
    PublicFamilies,
    PublicFamilyActivity,
    PublicFamilyMembers,
    PublicProfile,
)

from utils.supabase_api import request_table


def _rpc(name: str, payload: dict[str, Any]) -> Any:
    return request_table(f"rpc/{name}", "POST", payload=payload)


def list_families(user_id: str) -> list[dict[str, Any]]:
    membership_rows = request_table(
        "family_members",
        "GET",
        params={
            "select": "family_id",
            "user_id": f"eq.{UUID(user_id)}",
        },
    )
    family_ids = sorted({
        str(UUID(row["family_id"]))
        for row in membership_rows
    })
    if not family_ids:
        return []

    rows = request_table(
        "families",
        "GET",
        params={
            "select": "id,name,created_at,created_by",
            "id": f"in.({','.join(family_ids)})",
            "order": "created_at.asc",
        },
    )
    return [
        PublicFamilies.model_validate(row).model_dump(
            mode="json",
            include={"id", "name", "created_at"},
        )
        for row in rows
    ]


def get_family_member_role(family_id: str, user_id: str) -> str | None:
    rows = request_table(
        "family_members",
        "GET",
        params={
            "select": "member_role",
            "family_id": f"eq.{UUID(family_id)}",
            "user_id": f"eq.{UUID(user_id)}",
            "limit": "1",
        },
    )
    return rows[0]["member_role"] if rows else None


def list_family_members(family_id: str) -> list[dict[str, Any]]:
    family_id = str(UUID(family_id))
    rows = request_table(
        "family_members",
        "GET",
        params={
            "select": "family_id,user_id,member_role,joined_at",
            "family_id": f"eq.{family_id}",
            "order": "joined_at.asc",
        },
    )
    members = [
        PublicFamilyMembers.model_validate(row).model_dump(
            mode="json",
            include={"user_id", "member_role", "joined_at"},
        )
        for row in rows
    ]
    if not members:
        return []

    profile_rows = request_table(
        "profile",
        "GET",
        params={
            "select": "pk,name,family_id,user_id",
            "family_id": f"eq.{family_id}",
        },
    )
    names_by_user_id = {
        str(profile.user_id): profile.name
        for profile in (
            PublicProfile.model_validate(row) for row in profile_rows
        )
    }
    return [
        {**member, "name": names_by_user_id.get(member["user_id"])}
        for member in members
    ]


def list_family_activity(family_id: str) -> list[dict[str, Any]]:
    rows = request_table(
        "family_activity",
        "GET",
        params={
            "select": (
                "id,family_id,actor_id,action,entity_type,entity_id,"
                "before_data,after_data,occurred_at"
            ),
            "family_id": f"eq.{family_id}",
            "order": "occurred_at.desc",
            "limit": "100",
        },
    )
    return [
        PublicFamilyActivity.model_validate(row).model_dump(
            mode="json",
            include={
                "actor_id",
                "action",
                "entity_type",
                "entity_id",
                "before_data",
                "after_data",
                "occurred_at",
            },
        )
        for row in rows
    ]


def create_family(name: str) -> str:
    result = _rpc("create_family", {"p_name": name})
    if not isinstance(result, str):
        raise RuntimeError("Supabase did not return the new family ID")
    return str(UUID(result))


def create_family_invite(family_id: str, email: str) -> dict[str, str]:
    code = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(code.encode("utf-8")).hexdigest()
    expires_at = (
        datetime.now(timezone.utc) + timedelta(days=7)
    ).isoformat()

    _rpc(
        "create_family_invite",
        {
            "p_family_id": family_id,
            "p_email": email.strip().lower(),
            "p_token_hash": token_hash,
            "p_expires_at": expires_at,
        },
    )
    return {"invite_code": code, "expires_at": expires_at}


def accept_family_invite(code: str) -> str:
    token_hash = hashlib.sha256(code.encode("utf-8")).hexdigest()
    result = _rpc("accept_family_invite", {"p_token_hash": token_hash})
    if not isinstance(result, str):
        raise RuntimeError("Supabase did not return the joined family ID")
    return str(UUID(result))


def set_family_member_role(
    family_id: str,
    user_id: str,
    role: str,
) -> None:
    _rpc(
        "set_family_member_role",
        {
            "p_family_id": family_id,
            "p_user_id": user_id,
            "p_role": role,
        },
    )