from collections.abc import Callable
import math
from flask import Flask, Response, g, jsonify, request
from flask_cors import CORS
import os
from scripts.clothes_api import (
    create_clothing,
    delete_clothing,
    get_all_clothing,
    get_clothing_by_id,
    recommend_clothing,
    update_clothing,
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
    accept_family_invite,
    create_family,
    create_family_invite,
    list_families,
    list_family_activity,
    list_family_members,
    set_family_member_role,
)

app = Flask(__name__)
CORS(app)


def _optional_float_arg(name: str) -> float | None:
    value = request.args.get(name)
    return float(value) if value is not None else None


@app.errorhandler(SupabaseApiError)
def handle_supabase_api_error(error: SupabaseApiError):
    return jsonify({"error": str(error)}), error.status_code


@app.get("/health")
@require_supabase_user
def health():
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
    body = request.get_json()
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
    body = request.get_json()
    body["pk"] = id 
    body.setdefault("size", None)
    body.setdefault("size_system", None)

    errors = validate_item(body)
    if errors:
        print("Validation errors:", errors) 
        print("Request body:", body)      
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

    try:
        profile = create_profile(name.strip(), g.supabase_user_id)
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

    profile = update_profile(id, name.strip(), g.supabase_user_id)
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

@app.get("/api/families")
@require_supabase_user
def get_families():
    return jsonify({"families": list_families()}), 200


@app.post("/api/families")
@require_supabase_user
def post_family():
    body = request.get_json(silent=True)
    name = body.get("name") if isinstance(body, dict) else None

    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Family name is required"}), 400

    family_id = create_family(name.strip())
    return jsonify({"family_id": family_id}), 201


@app.get("/api/families/<uuid:family_id>/members")
@require_supabase_user
def get_family_members(family_id):
    return jsonify({
        "members": list_family_members(str(family_id)),
    }), 200


@app.get("/api/families/<uuid:family_id>/overview")
@require_supabase_user
def get_family_overview(family_id):
    family_id = str(family_id)
    return jsonify({
        "members": list_family_members(family_id),
        "clothes": get_all_clothing(family_id=family_id),
    }), 200


@app.get("/api/families/<uuid:family_id>/activity")
@require_supabase_user
def get_family_activity(family_id):
    return jsonify({
        "activity": list_family_activity(str(family_id)),
    }), 200


@app.post("/api/families/<uuid:family_id>/invites")
@require_supabase_user
def post_family_invite(family_id):
    body = request.get_json(silent=True)
    email = body.get("email") if isinstance(body, dict) else None

    if not isinstance(email, str) or "@" not in email or " " in email:
        return jsonify({"error": "A valid email is required"}), 400

    invite = create_family_invite(str(family_id), email)
    return jsonify(invite), 201


@app.post("/api/family-invites/accept")
@require_supabase_user
def post_accept_family_invite():
    body = request.get_json(silent=True)
    code = body.get("code") if isinstance(body, dict) else None

    if not isinstance(code, str) or not code:
        return jsonify({"error": "Invite code is required"}), 400

    family_id = accept_family_invite(code)
    return jsonify({"family_id": family_id}), 200


@app.patch("/api/families/<uuid:family_id>/members/<uuid:user_id>")
@require_supabase_user
def patch_family_member_role(family_id, user_id):
    body = request.get_json(silent=True)
    role = body.get("role") if isinstance(body, dict) else None

    if role not in {"admin", "member"}:
        return jsonify({"error": "Role must be admin or member"}), 400

    set_family_member_role(str(family_id), str(user_id), role)
    return jsonify({"message": "Role updated"}), 200



if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
