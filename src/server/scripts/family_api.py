import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any

from utils.supabase_api import request_table


def _rpc(name: str, payload: dict[str, Any]) -> Any:
    return request_table(f"rpc/{name}", "POST", payload=payload)


def list_families() -> list[dict[str, Any]]:
    return request_table(
        "families",
        "GET",
        params={"select": "id,name,created_at", "order": "created_at.asc"},
    )


def list_family_members(family_id: str) -> list[dict[str, Any]]:
    return request_table(
        "family_members",
        "GET",
        params={
            "select": "user_id,member_role,joined_at",
            "family_id": f"eq.{family_id}",
            "order": "joined_at.asc",
        },
    )


def list_family_activity(family_id: str) -> list[dict[str, Any]]:
    return request_table(
        "family_activity",
        "GET",
        params={
            "select": (
                "actor_id,action,entity_type,entity_id,"
                "before_data,after_data,occurred_at"
            ),
            "family_id": f"eq.{family_id}",
            "order": "occurred_at.desc",
            "limit": "100",
        },
    )


def create_family(name: str) -> str:
    result = _rpc("create_family", {"p_name": name})
    if not isinstance(result, str):
        raise RuntimeError("Supabase did not return the new family ID")
    return result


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
    return result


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