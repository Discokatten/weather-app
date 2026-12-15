from typing import Any
from uuid import UUID

from pydantic import TypeAdapter

from supabase_types import (
    PublicClothingComment,
    PublicClothingCommentInsert,
)
from utils.supabase_api import request_table

_COMMENT_ADAPTER = TypeAdapter(PublicClothingCommentInsert)
_COMMENT_FIELDS = "id,clothing_pk,family_id,user_id,content,created_at"


def list_clothing_comments(clothing_pk: int) -> list[dict[str, Any]]:
    rows = request_table(
        "clothing_comments",
        "GET",
        params={
            "select": _COMMENT_FIELDS,
            "clothing_pk": f"eq.{clothing_pk}",
            "order": "created_at.asc",
            "limit": "100",
        },
    )
    return [_row_to_dict(row) for row in rows]


def create_clothing_comment(
    clothing_pk: int,
    family_id: str,
    user_id: str,
    content: str,
) -> dict[str, Any]:
    payload: PublicClothingCommentInsert = {
        "clothing_pk": clothing_pk,
        "family_id": UUID(family_id),
        "user_id": UUID(user_id),
        "content": content,
    }
    rows = request_table(
        "clothing_comments",
        "POST",
        params={"select": _COMMENT_FIELDS},
        payload=_COMMENT_ADAPTER.dump_python(
            _COMMENT_ADAPTER.validate_python(payload),
            mode="json",
        ),
        prefer="return=representation",
    )
    if not rows:
        raise RuntimeError("Supabase did not return the created clothing comment")
    return _row_to_dict(rows[0])


def get_clothing_comment(
    clothing_pk: int,
    comment_id: int,
) -> dict[str, Any] | None:
    rows = request_table(
        "clothing_comments",
        "GET",
        params={
            "select": _COMMENT_FIELDS,
            "clothing_pk": f"eq.{clothing_pk}",
            "id": f"eq.{comment_id}",
            "limit": "1",
        },
    )
    return _row_to_dict(rows[0]) if rows else None


def update_clothing_comment(
    clothing_pk: int,
    comment_id: int,
    content: str,
) -> dict[str, Any] | None:
    rows = request_table(
        "clothing_comments",
        "PATCH",
        params={
            "select": _COMMENT_FIELDS,
            "clothing_pk": f"eq.{clothing_pk}",
            "id": f"eq.{comment_id}",
        },
        payload={"content": content},
        prefer="return=representation",
    )
    return _row_to_dict(rows[0]) if rows else None


def delete_clothing_comment(clothing_pk: int, comment_id: int) -> bool:
    rows = request_table(
        "clothing_comments",
        "DELETE",
        params={
            "select": "id",
            "clothing_pk": f"eq.{clothing_pk}",
            "id": f"eq.{comment_id}",
        },
        prefer="return=representation",
    )
    return bool(rows)


def _row_to_dict(row: dict[str, Any]) -> dict[str, Any]:
    return PublicClothingComment.model_validate(row).model_dump(mode="json")
