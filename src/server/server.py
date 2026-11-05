from collections.abc import Callable

from flask import Flask, Response, jsonify, request
from flask_cors import CORS
import os
from scripts.clothes_api import get_all_clothing, create_clothing, update_clothing, get_clothing_by_id,delete_clothing
from scripts.profile_api import get_single_profile, get_all_profiles, create_profile, update_profile, delete_profile
from scripts.get_weather import get_current_weather,get_hourly_weather,get_daily_weather
from utils.validate import validate_item
from utils.auth import require_supabase_user


app = Flask(__name__)
CORS(app)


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
def return_clothes():
    data = get_all_clothing(
        size=request.args.get("size"),
        season=request.args.get("season"),
        weather=request.args.get("weather"),
    )
    return jsonify({"clothes": data}), 200

@app.get("/api/clothes/<int:id>")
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
def get_profiles():
    data = get_all_profiles()
    return jsonify({'users':data}),200 

@app.get("/api/profile/<int:id>")
@require_supabase_user
def get_one_profile(id:int):
    profile = get_single_profile(id)
    print(profile)
    if not profile:
        return jsonify({"error": "Not found"}), 404
    return jsonify({'user':profile}), 200

@app.post("/api/profile")
@require_supabase_user
def add_profile():
    body = request.get_json()
    name = body.get("name") if isinstance(body, dict) else None

    if not name:
        return jsonify({"error": "Name is required"}), 400

    try:
        profile = create_profile(name)
    except ValueError as e:
        return jsonify({"error": str(e)}), 409

    return jsonify({
        "user": profile
    }), 201

    
@app.put("/api/profile/<int:id>")
@require_supabase_user
def put_profile(id: int):
    body = request.get_json()
    name = body.get("name") if isinstance(body, dict) else None

    if not name:
        return jsonify({"error": "Name is required"}), 400

    try:
        update_profile(id, name)
    except ValueError as e:
        return jsonify({"error": str(e)}), 409

    profile = get_single_profile(id)
    if not profile:
        return jsonify({"error": "Not found"}), 404
    return jsonify({'user':profile}), 200


@app.delete("/api/profile/<int:id>")
@require_supabase_user
def delete_prof(id: int):
    profile = delete_profile(id)
    if not profile:
        return jsonify({"error": "Not found"}), 404
    return jsonify({"message":"deleted","user":profile}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
