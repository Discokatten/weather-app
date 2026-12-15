from unittest.mock import Mock

import pytest


FAMILY_ID = "00000000-0000-0000-0000-000000000001"
USER_ID = "00000000-0000-0000-0000-000000000002"
OTHER_USER_ID = "00000000-0000-0000-0000-000000000003"
CLOTHING_ID = 42


def test_list_clothing_comments_includes_family_member_names(
    client, mocker
):
    mocker.patch(
        "server.get_clothing_by_id",
        return_value={"id": CLOTHING_ID, "family_id": FAMILY_ID},
    )
    mocker.patch("server.get_family_member_role", return_value="member")
    mocker.patch(
        "server.list_clothing_comments",
        return_value=[
            {
                "id": 3,
                "clothing_pk": CLOTHING_ID,
                "family_id": FAMILY_ID,
                "user_id": USER_ID,
                "content": "Looks warm!",
                "created_at": "2026-12-14T12:00:00+00:00",
            }
        ],
    )
    list_members = mocker.patch(
        "server.list_family_members",
        return_value=[{"user_id": USER_ID, "name": "Nora"}],
    )
    mocker.patch("server.get_family_owner_id", return_value=OTHER_USER_ID)

    response = client.get(f"/api/clothes/{CLOTHING_ID}/comments")

    assert response.status_code == 200
    assert response.json["comments"][0]["author_name"] == "Nora"
    assert response.json["comments"][0]["content"] == "Looks warm!"
    list_members.assert_called_once_with(FAMILY_ID)


def test_clothing_comments_are_not_available_to_non_members(
    client, mocker
):
    mocker.patch(
        "server.get_clothing_by_id",
        return_value={"id": CLOTHING_ID, "family_id": FAMILY_ID},
    )
    mocker.patch("server.get_family_member_role", return_value=None)
    list_comments = mocker.patch("server.list_clothing_comments")

    response = client.get(f"/api/clothes/{CLOTHING_ID}/comments")

    assert response.status_code == 404
    assert response.json == {"error": "Family clothing not found"}
    list_comments.assert_not_called()


def test_comments_cannot_be_added_to_non_family_clothing(
    client, mocker
):
    get_family_role = mocker.patch("server.get_family_member_role")
    create_comment = mocker.patch("server.create_clothing_comment")
    mocker.patch(
        "server.get_clothing_by_id",
        return_value={"id": CLOTHING_ID, "family_id": None},
    )

    response = client.post(
        f"/api/clothes/{CLOTHING_ID}/comments",
        json={"content": "Nice!"},
    )

    assert response.status_code == 404
    assert response.json == {"error": "Family clothing not found"}
    get_family_role.assert_not_called()
    create_comment.assert_not_called()


def test_create_clothing_comment_uses_verified_user_and_family(
    client, mocker
):
    mocker.patch(
        "server.get_clothing_by_id",
        return_value={"id": CLOTHING_ID, "family_id": FAMILY_ID},
    )
    mocker.patch("server.get_family_member_role", return_value="member")
    mocker.patch(
        "server.list_family_members",
        return_value=[{"user_id": USER_ID, "name": "Nora"}],
    )
    mocker.patch("server.get_family_owner_id", return_value=OTHER_USER_ID)
    create_comment = mocker.patch(
        "server.create_clothing_comment",
        return_value={
            "id": 3,
            "clothing_pk": CLOTHING_ID,
            "family_id": FAMILY_ID,
            "user_id": USER_ID,
            "content": "Looks warm!",
            "created_at": "2026-12-14T12:00:00+00:00",
        },
    )

    response = client.post(
        f"/api/clothes/{CLOTHING_ID}/comments",
        json={"content": "  Looks warm!  ", "user_id": "forged-user"},
    )

    assert response.status_code == 201
    assert response.json["comment"]["author_name"] == "Nora"
    create_comment.assert_called_once_with(
        CLOTHING_ID,
        FAMILY_ID,
        USER_ID,
        "Looks warm!",
    )


@pytest.mark.parametrize(
    "content",
    ["", "   ", "x" * 501, 42, None],
)
def test_create_clothing_comment_rejects_invalid_content(
    client, mocker, content
):
    create_comment = mocker.patch("server.create_clothing_comment")

    response = client.post(
        f"/api/clothes/{CLOTHING_ID}/comments",
        json={"content": content},
    )

    assert response.status_code == 400
    create_comment.assert_not_called()


def test_create_clothing_comment_persists_with_user_token(
    app, monkeypatch, mocker
):
    from flask import g

    from scripts.clothing_comments import create_clothing_comment

    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", "publishable-test-key")
    response = Mock(
        ok=True,
        content=(
            b'[{"id":3,"clothing_pk":42,'
            b'"family_id":"00000000-0000-0000-0000-000000000001",'
            b'"user_id":"00000000-0000-0000-0000-000000000002",'
            b'"content":"Looks warm!",'
            b'"created_at":"2026-12-14T12:00:00+00:00"}]'
        ),
    )
    response.json.return_value = [
        {
            "id": 3,
            "clothing_pk": 42,
            "family_id": FAMILY_ID,
            "user_id": USER_ID,
            "content": "Looks warm!",
            "created_at": "2026-12-14T12:00:00+00:00",
        }
    ]
    send = mocker.patch(
        "utils.supabase_api.requests.request",
        return_value=response,
    )

    with app.test_request_context("/api/clothes/42/comments"):
        g.supabase_access_token = "family-user-token"
        comment = create_clothing_comment(
            CLOTHING_ID,
            FAMILY_ID,
            USER_ID,
            "Looks warm!",
        )

    assert comment["content"] == "Looks warm!"
    send.assert_called_once()
    assert send.call_args.args == (
        "POST",
        "https://example.supabase.co/rest/v1/clothing_comments",
    )
    assert send.call_args.kwargs["headers"]["Authorization"] == (
        "Bearer family-user-token"
    )
    assert send.call_args.kwargs["json"] == {
        "clothing_pk": CLOTHING_ID,
        "family_id": FAMILY_ID,
        "user_id": USER_ID,
        "content": "Looks warm!",
    }


def test_author_can_edit_own_comment(client, mocker):
    mocker.patch(
        "server.get_clothing_by_id",
        return_value={"id": CLOTHING_ID, "family_id": FAMILY_ID},
    )
    mocker.patch("server.get_family_member_role", return_value="member")
    mocker.patch(
        "server.get_clothing_comment",
        return_value={
            "id": 3,
            "clothing_pk": CLOTHING_ID,
            "family_id": FAMILY_ID,
            "user_id": USER_ID,
            "content": "Old text",
            "created_at": "2026-12-14T12:00:00+00:00",
        },
    )
    mocker.patch(
        "server.list_family_members",
        return_value=[{"user_id": USER_ID, "name": "Nora"}],
    )
    mocker.patch("server.get_family_owner_id", return_value=OTHER_USER_ID)
    update_comment = mocker.patch(
        "server.update_clothing_comment",
        return_value={
            "id": 3,
            "clothing_pk": CLOTHING_ID,
            "family_id": FAMILY_ID,
            "user_id": USER_ID,
            "content": "Updated text",
            "created_at": "2026-12-14T12:00:00+00:00",
        },
    )

    response = client.patch(
        f"/api/clothes/{CLOTHING_ID}/comments/3",
        json={"content": "  Updated text "},
    )

    assert response.status_code == 200
    assert response.json["comment"]["content"] == "Updated text"
    assert response.json["comment"]["can_edit"] is True
    update_comment.assert_called_once_with(
        CLOTHING_ID, 3, "Updated text"
    )


def test_member_cannot_edit_another_members_comment(client, mocker):
    mocker.patch(
        "server.get_clothing_by_id",
        return_value={"id": CLOTHING_ID, "family_id": FAMILY_ID},
    )
    mocker.patch("server.get_family_member_role", return_value="member")
    mocker.patch(
        "server.get_clothing_comment",
        return_value={
            "id": 3,
            "clothing_pk": CLOTHING_ID,
            "family_id": FAMILY_ID,
            "user_id": OTHER_USER_ID,
            "content": "Keep this",
            "created_at": "2026-12-14T12:00:00+00:00",
        },
    )
    update_comment = mocker.patch("server.update_clothing_comment")

    response = client.patch(
        f"/api/clothes/{CLOTHING_ID}/comments/3",
        json={"content": "Unauthorized edit"},
    )

    assert response.status_code == 403
    update_comment.assert_not_called()


def test_family_owner_can_delete_any_members_comment(client, mocker):
    mocker.patch(
        "server.get_clothing_by_id",
        return_value={"id": CLOTHING_ID, "family_id": FAMILY_ID},
    )
    mocker.patch("server.get_family_member_role", return_value="member")
    mocker.patch(
        "server.get_clothing_comment",
        return_value={
            "id": 3,
            "clothing_pk": CLOTHING_ID,
            "family_id": FAMILY_ID,
            "user_id": OTHER_USER_ID,
            "content": "Remove this",
            "created_at": "2026-12-14T12:00:00+00:00",
        },
    )
    mocker.patch("server.get_family_owner_id", return_value=USER_ID)
    delete_comment = mocker.patch(
        "server.delete_clothing_comment",
        return_value=True,
    )

    response = client.delete(f"/api/clothes/{CLOTHING_ID}/comments/3")

    assert response.status_code == 200
    delete_comment.assert_called_once_with(CLOTHING_ID, 3)


def test_regular_member_cannot_delete_another_members_comment(
    client, mocker
):
    mocker.patch(
        "server.get_clothing_by_id",
        return_value={"id": CLOTHING_ID, "family_id": FAMILY_ID},
    )
    mocker.patch("server.get_family_member_role", return_value="member")
    mocker.patch(
        "server.get_clothing_comment",
        return_value={
            "id": 3,
            "clothing_pk": CLOTHING_ID,
            "family_id": FAMILY_ID,
            "user_id": OTHER_USER_ID,
            "content": "Keep this",
            "created_at": "2026-12-14T12:00:00+00:00",
        },
    )
    mocker.patch("server.get_family_owner_id", return_value=OTHER_USER_ID)
    delete_comment = mocker.patch("server.delete_clothing_comment")

    response = client.delete(f"/api/clothes/{CLOTHING_ID}/comments/3")

    assert response.status_code == 403
    delete_comment.assert_not_called()


def test_family_owner_lookup_uses_family_creator_id(mocker):
    from scripts.family_api import get_family_owner_id

    request_table = mocker.patch(
        "scripts.family_api.request_table",
        return_value=[{"created_by": USER_ID}],
    )

    assert get_family_owner_id(FAMILY_ID) == USER_ID
    request_table.assert_called_once_with(
        "families",
        "GET",
        params={
            "select": "created_by",
            "id": f"eq.{FAMILY_ID}",
            "limit": "1",
        },
    )
