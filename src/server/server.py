from collections.abc import Callable
import logging
import math
import os
from time import perf_counter
from typing import Any
from flask import Flask, Response, g, jsonify, request
from werkzeug.exceptions import RequestEntityTooLarge
from flask_cors import CORS
from scripts.clothes_api import (
    create_clothing,
    delete_clothing,
    get_all_clothing,
    get_clothing_by_id,
    recommend_clothing,
    update_clothing,
)
from scripts.clothing_comments import (
    create_clothing_comment,
    delete_clothing_comment,
    get_clothing_comment,
    list_clothing_comments,
    update_clothing_comment,
)
from scripts.profile_api import (
    ProfileConflictError,
    create_profile,
    delete_profile,
    get_current_profile,
    get_single_profile,
    update_profile,
)
from scripts.get_weather import get_current_weather,get_hourly_weather,get_daily_weather
from utils.validate import validate_item
from utils.auth import forward_optional_supabase_token, require_supabase_user
from utils.supabase_api import SupabaseApiError
from scripts.family_api import (
    accept_family_invite_from_link,
    approve_family_join_request,
    create_family,
    create_family_invite,
    get_family_member_role,
    get_family_owner_id,
    list_families,
    list_family_activity,
    list_family_join_requests,
    list_family_members,
    reject_family_join_request,
    request_family_join,
    set_family_member_role,
)
from utils.consts import (
    MAX_FAMILY_NAME_LENGTH,
    MAX_INVITE_CODE_LENGTH,
    MAX_INVITE_EMAIL_LENGTH,
    MAX_PROFILE_NAME_LENGTH,
)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024
cors_origins = [
    origin.strip().rstrip("/")
    for origin in os.environ.get(
        "CORS_ORIGINS",
        "http://localhost:3000",
    ).split(",")
    if origin.strip()
]
if "*" in cors_origins:
    raise ValueError("CORS_ORIGINS must not include a wildcard")
CORS(app, origins=cors_origins)

@app.before_request
def start_request_timer():
    g.request_started_at = perf_counter()


@app.after_request
def log_request(response: Response) -> Response:
    duration_ms = (perf_counter() - g.request_started_at) * 1000
    route = request.url_rule.rule if request.url_rule else "unmatched"
    level = (
        logging.ERROR
        if response.status_code >= 500
        else logging.WARNING
        if response.status_code >= 400
        else logging.INFO
    )
    app.logger.log(
        level,
        "HTTP %s %s %s %.1fms",
        request.method,
        route,
        response.status_code,
        duration_ms,
    )
    return response


def _optional_float_arg(name: str) -> float | None:
    value = request.args.get(name)
    return float(value) if value is not None else None


@app.errorhandler(SupabaseApiError)
def handle_supabase_api_error(error: SupabaseApiError):
    return jsonify({"error": str(error)}), error.status_code


@app.errorhandler(RequestEntityTooLarge)
def handle_request_entity_too_large(_error: RequestEntityTooLarge):
    return jsonify({"error": "Request body must be 1 MiB or smaller"}), 413


@app.get("/health")
@require_supabase_user
def health():
    return {"status": "ok"}


@app.get("/healthz")
def liveness():
    return {"status": "ok"}


# weather api
def _weather_response(fetch_weather: Callable[[], object]) -> tuple[Response, int]:
    try:
        return jsonify(fetch_weather()), 200
    except Exception:
        app.logger.exception("Failed to fetch weather data from Open-Meteo")
        return jsonify({"error": "Weather data is temporarily unavailable"}), 502


@app.get("/api/weather/current")
def current_weather():
    return _weather_response(get_current_weather)


@app.get("/api/weather/hourly")
def hourly_weather():
    return _weather_response(get_hourly_weather)


@app.get("/api/weather/daily")
def daily_weather():
    return _weather_response(get_daily_weather)


# clothes api
@app.route("/api/clothes", methods=['GET'])
@forward_optional_supabase_token
def return_clothes():
    data = get_all_clothing(
        size=request.args.get("size"),
        season=request.args.get("season"),
        weather=request.args.get("weather"),
    )
    return jsonify({"clothes": data}), 200


@app.get("/api/clothes/recommendations")
@forward_optional_supabase_token
def return_clothing_recommendations():
    temperature_value = request.args.get("temperature")
    if temperature_value is None:
        return jsonify({"clothes": []}), 200

    try:
        temperature = float(temperature_value)
        precipitation_probability = _optional_float_arg(
            "precipitation_probability"
        )
        rain = _optional_float_arg("rain")
    except ValueError:
        return jsonify({"error": "Weather values must be valid numbers"}), 400

    if not all(
        math.isfinite(value)
        for value in (temperature, precipitation_probability, rain)
        if value is not None
    ):
        return jsonify({"error": "Weather values must be finite numbers"}), 400
    if (
        precipitation_probability is not None
        and not 0 <= precipitation_probability <= 100
    ):
        return jsonify(
            {"error": "Precipitation probability must be between 0 and 100"}
        ), 400
    if rain is not None and rain < 0:
        return jsonify({"error": "Rain amount cannot be negative"}), 400

    clothes = recommend_clothing(
        temperature,
        precipitation_probability,
        rain,
        get_all_clothing(),
    )
    return jsonify({"clothes": clothes}), 200


@app.get("/api/clothes/<int:id>")
@forward_optional_supabase_token
def get_one_item(id: int):
    item = get_clothing_by_id(id)
    if not item:
        return jsonify({"error": "Not found"}), 404
    return jsonify({"clothes": item}), 200

@app.post("/api/clothes")
@require_supabase_user
def add_clothes():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    # set missing values
    body.setdefault("size", None)
    body.setdefault("size_system", None)
    body.setdefault("weather", [])
    body.setdefault("season", [])
    
    errors = validate_item(body)
    if errors:
        return jsonify({"errors": errors}), 422
    # get id for new item
    try:
        new_pk = create_clothing(body)
    except ValueError as e:
        return jsonify({"error": str(e)}), 409
    body["id"] = new_pk

    return jsonify({
        "message": "created",
        "item": body
    }), 201

@app.put("/api/clothes/<int:id>")
@require_supabase_user
def put_clothing(id: int):
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    body["pk"] = id 
    body.setdefault("size", None)
    body.setdefault("size_system", None)

    errors = validate_item(body)
    if errors:
        return jsonify({"errors": errors}), 422

    try:
        update_clothing(body)
    except ValueError as e:
        return jsonify({"error": str(e)}), 409

    return jsonify({"message":"updated","id": id}), 200


@app.delete("/api/clothes/<int:id>")
@require_supabase_user
def delete_item(id: int):
    item = delete_clothing(id)
    if not item:
        return jsonify({"error": "Not found"}), 404
    return jsonify({"message":"deleted","id": item}), 200


# profile api
@app.route("/api/profile")
@require_supabase_user
def get_profile():
    profile = get_current_profile(g.supabase_user_id)
    return jsonify({"user": profile}), 200

@app.get("/api/profile/<int:id>")
@require_supabase_user
def get_one_profile(id:int):
    profile = get_single_profile(id, g.supabase_user_id)
    if not profile:
        return jsonify({"error": "Not found"}), 404
    return jsonify({"user": profile}), 200

@app.post("/api/profile")
@require_supabase_user
def add_profile():
    body = request.get_json(silent=True)
    name = body.get("name") if isinstance(body, dict) else None

    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Name is required"}), 400
    name = name.strip()
    if len(name) > MAX_PROFILE_NAME_LENGTH:
        return jsonify({
            "error": (
                f"Name must be {MAX_PROFILE_NAME_LENGTH} characters or fewer"
            )
        }), 400

    try:
        profile = create_profile(name, g.supabase_user_id)
    except ProfileConflictError as error:
        return jsonify({"error": str(error)}), 409
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    return jsonify({"user": profile}), 201

@app.put("/api/profile/<int:id>")
@require_supabase_user
def put_profile(id: int):
    body = request.get_json(silent=True)
    name = body.get("name") if isinstance(body, dict) else None

    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Name is required"}), 400
    name = name.strip()
    if len(name) > MAX_PROFILE_NAME_LENGTH:
        return jsonify({
            "error": (
                f"Name must be {MAX_PROFILE_NAME_LENGTH} characters or fewer"
            )
        }), 400

    profile = update_profile(id, name, g.supabase_user_id)
    if not profile:
        return jsonify({"error": "Not found"}), 404
    return jsonify({"user": profile}), 200


@app.delete("/api/profile/<int:id>")
@require_supabase_user
def delete_prof(id: int):
    deleted = delete_profile(id, g.supabase_user_id)
    if not deleted:
        return jsonify({"error": "Not found"}), 404
    return jsonify({"message": "deleted", "id": id}), 200

# family

def _family_access_error(
    family_id: str,
    *,
    require_admin: bool = False,
) -> tuple[Response, int] | None:
    role = get_family_member_role(family_id, g.supabase_user_id)
    if role is None:
        return jsonify({"error": "Family not found"}), 404
    if require_admin and role not in {"admin", "owner"}:
        return jsonify({"error": "Admin role required"}), 403
    return None


def _family_owner_access_error(family_id: str) -> tuple[Response, int] | None:
    role = get_family_member_role(family_id, g.supabase_user_id)
    if role is None:
        return jsonify({"error": "Family not found"}), 404
    if role != "owner":
        return jsonify({"error": "Family owner required"}), 403
    return None


def _family_member_names(family_id: str) -> dict[str, str]:
    return {
        member["user_id"]: member.get("name") or "Familjemedlem"
        for member in list_family_members(family_id)
    }


def _family_clothing_for_member(
    clothing_id: int,
) -> tuple[dict[str, Any] | None, str | None]:
    item = get_clothing_by_id(clothing_id)
    if not item or not item.get("family_id"):
        return None, None

    family_id = str(item["family_id"])
    if get_family_member_role(family_id, g.supabase_user_id) is None:
        return None, None
    return item, family_id


def _decorate_clothing_comment(
    comment: dict[str, Any],
    author_names: dict[str, str],
    family_owner_id: str | None,
) -> dict[str, Any]:
    is_author = comment["user_id"] == g.supabase_user_id
    return {
        **comment,
        "author_name": author_names.get(
            comment["user_id"], "Familjemedlem"
        ),
        "can_edit": is_author,
        "can_delete": is_author or family_owner_id == g.supabase_user_id,
    }


@app.get("/api/clothes/<int:clothing_id>/comments")
@require_supabase_user
def get_clothing_item_comments(clothing_id: int):
    _, family_id = _family_clothing_for_member(clothing_id)
    if family_id is None:
        return jsonify({"error": "Family clothing not found"}), 404

    author_names = _family_member_names(family_id)
    family_owner_id = get_family_owner_id(family_id)
    comments = [
        _decorate_clothing_comment(comment, author_names, family_owner_id)
        for comment in list_clothing_comments(clothing_id)
    ]
    return jsonify({"comments": comments}), 200


@app.post("/api/clothes/<int:clothing_id>/comments")
@require_supabase_user
def post_clothing_item_comment(clothing_id: int):
    body = request.get_json(silent=True)
    content = body.get("content") if isinstance(body, dict) else None
    if not isinstance(content, str):
        return jsonify({"error": "Comment content is required"}), 400

    content = content.strip()
    if not content:
        return jsonify({"error": "Comment cannot be empty"}), 400
    if len(content) > 500:
        return jsonify({"error": "Comment must be 500 characters or fewer"}), 400

    _, family_id = _family_clothing_for_member(clothing_id)
    if family_id is None:
        return jsonify({"error": "Family clothing not found"}), 404

    author_names = _family_member_names(family_id)
    family_owner_id = get_family_owner_id(family_id)
    comment = create_clothing_comment(
        clothing_id,
        family_id,
        g.supabase_user_id,
        content,
    )
    return jsonify({
        "comment": _decorate_clothing_comment(
            comment, author_names, family_owner_id
        ),
    }), 201


@app.patch("/api/clothes/<int:clothing_id>/comments/<int:comment_id>")
@require_supabase_user
def patch_clothing_item_comment(clothing_id: int, comment_id: int):
    body = request.get_json(silent=True)
    content = body.get("content") if isinstance(body, dict) else None
    if not isinstance(content, str):
        return jsonify({"error": "Comment content is required"}), 400

    content = content.strip()
    if not content:
        return jsonify({"error": "Comment cannot be empty"}), 400
    if len(content) > 500:
        return jsonify({"error": "Comment must be 500 characters or fewer"}), 400

    _, family_id = _family_clothing_for_member(clothing_id)
    if family_id is None:
        return jsonify({"error": "Family clothing not found"}), 404

    comment = get_clothing_comment(clothing_id, comment_id)
    if not comment or comment["family_id"] != family_id:
        return jsonify({"error": "Comment not found"}), 404
    if comment["user_id"] != g.supabase_user_id:
        return jsonify({"error": "You can only edit your own comments"}), 403

    author_names = _family_member_names(family_id)
    family_owner_id = get_family_owner_id(family_id)
    updated = update_clothing_comment(clothing_id, comment_id, content)
    if not updated:
        return jsonify({"error": "Comment not found"}), 404

    return jsonify({
        "comment": _decorate_clothing_comment(
            updated, author_names, family_owner_id
        ),
    }), 200


@app.delete("/api/clothes/<int:clothing_id>/comments/<int:comment_id>")
@require_supabase_user
def delete_clothing_item_comment(clothing_id: int, comment_id: int):
    _, family_id = _family_clothing_for_member(clothing_id)
    if family_id is None:
        return jsonify({"error": "Family clothing not found"}), 404

    comment = get_clothing_comment(clothing_id, comment_id)
    if not comment or comment["family_id"] != family_id:
        return jsonify({"error": "Comment not found"}), 404

    is_author = comment["user_id"] == g.supabase_user_id
    is_owner = get_family_owner_id(family_id) == g.supabase_user_id
    if not is_author and not is_owner:
        return jsonify({
            "error": "Only the author or family owner can delete comments"
        }), 403

    if not delete_clothing_comment(clothing_id, comment_id):
        return jsonify({"error": "Comment not found"}), 404
    return jsonify({"message": "Comment deleted"}), 200


@app.get("/api/families")
@require_supabase_user
def get_families():
    return jsonify({"families": list_families(g.supabase_user_id)}), 200


@app.post("/api/families")
@require_supabase_user
def post_family():
    body = request.get_json(silent=True)
    name = body.get("name") if isinstance(body, dict) else None

    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Family name is required"}), 400
    name = name.strip()
    if len(name) > MAX_FAMILY_NAME_LENGTH:
        return jsonify({
            "error": (
                "Family name must be "
                f"{MAX_FAMILY_NAME_LENGTH} characters or fewer"
            )
        }), 400

    family_id = create_family(name)
    return jsonify({"family_id": family_id}), 201


@app.get("/api/families/<uuid:family_id>/members")
@require_supabase_user
def get_family_members(family_id):
    family_id = str(family_id)
    access_error = _family_access_error(family_id)
    if access_error:
        return access_error
    return jsonify({
        "members": list_family_members(family_id),
    }), 200


@app.get("/api/families/<uuid:family_id>/overview")
@require_supabase_user
def get_family_overview(family_id):
    family_id = str(family_id)
    access_error = _family_access_error(family_id)
    if access_error:
        return access_error
    return jsonify({
        "members": list_family_members(family_id),
        "clothes": get_all_clothing(family_id=family_id),
    }), 200


@app.get("/api/families/<uuid:family_id>/activity")
@require_supabase_user
def get_family_activity(family_id):
    family_id = str(family_id)
    access_error = _family_access_error(family_id)
    if access_error:
        return access_error
    return jsonify({
        "activity": list_family_activity(family_id),
    }), 200


@app.post("/api/families/<uuid:family_id>/invites")
@require_supabase_user
def post_family_invite(family_id):
    family_id = str(family_id)
    access_error = _family_owner_access_error(family_id)
    if access_error:
        return access_error
    body = request.get_json(silent=True)
    email = body.get("email") if isinstance(body, dict) else None
    if (
        not isinstance(email, str)
        or not email.strip()
        or len(email.strip()) > MAX_INVITE_EMAIL_LENGTH
        or "@" not in email
        or any(character.isspace() for character in email)
    ):
        return jsonify({"error": "A valid email is required"}), 400

    invite = create_family_invite(family_id, email)
    return jsonify(invite), 201


@app.post("/api/family-invites/request")
@require_supabase_user
def post_family_join_request():
    body = request.get_json(silent=True)
    code = body.get("code") if isinstance(body, dict) else None

    if (
        not isinstance(code, str)
        or not code
        or len(code) > MAX_INVITE_CODE_LENGTH
    ):
        return jsonify({"error": "Invite code is required"}), 400

    request_id = request_family_join(code)
    return jsonify({"request_id": request_id, "status": "pending"}), 202


@app.post("/api/family-invites/accept-link")
@require_supabase_user
def post_accept_family_invite_from_link():
    body = request.get_json(silent=True)
    code = body.get("code") if isinstance(body, dict) else None
    if (
        not isinstance(code, str)
        or not code
        or len(code) > MAX_INVITE_CODE_LENGTH
    ):
        return jsonify({"error": "Invite code is required"}), 400

    family_id = accept_family_invite_from_link(code)
    return jsonify({"family_id": family_id}), 200


@app.get("/api/families/<uuid:family_id>/join-requests")
@require_supabase_user
def get_family_join_requests(family_id):
    family_id = str(family_id)
    access_error = _family_owner_access_error(family_id)
    if access_error:
        return access_error
    return jsonify({
        "requests": list_family_join_requests(family_id),
    }), 200


@app.post(
    "/api/families/<uuid:family_id>/join-requests/<uuid:request_id>/approve"
)
@require_supabase_user
def post_approve_family_join_request(family_id, request_id):
    access_error = _family_owner_access_error(str(family_id))
    if access_error:
        return access_error
    approve_family_join_request(str(request_id))
    return jsonify({"status": "approved"}), 200


@app.post(
    "/api/families/<uuid:family_id>/join-requests/<uuid:request_id>/reject"
)
@require_supabase_user
def post_reject_family_join_request(family_id, request_id):
    access_error = _family_owner_access_error(str(family_id))
    if access_error:
        return access_error
    reject_family_join_request(str(request_id))
    return jsonify({"status": "rejected"}), 200


@app.patch("/api/families/<uuid:family_id>/members/<uuid:user_id>")
@require_supabase_user
def patch_family_member_role(family_id, user_id):
    family_id = str(family_id)
    access_error = _family_access_error(family_id, require_admin=True)
    if access_error:
        return access_error
    body = request.get_json(silent=True)
    role = body.get("role") if isinstance(body, dict) else None

    if role not in {"admin", "member"}:
        return jsonify({"error": "Role must be admin or member"}), 400

    set_family_member_role(family_id, str(user_id), role)
    return jsonify({"message": "Role updated"}), 200



if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
