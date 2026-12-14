from typing import Any
from uuid import UUID

from pydantic import TypeAdapter

from supabase_types import (
    PublicClothing,
    PublicClothingInsert,
    PublicClothingSeason,
    PublicClothingSeasonInsert,
    PublicClothingWeather,
    PublicClothingWeatherInsert,
)

from utils.supabase_api import request_table

_CLOTHING_INSERT_ADAPTER = TypeAdapter(PublicClothingInsert)
_SEASON_INSERT_ADAPTER = TypeAdapter(PublicClothingSeasonInsert)
_WEATHER_INSERT_ADAPTER = TypeAdapter(PublicClothingWeatherInsert)

_CLOTHING_SELECT = (
    "*,clothing_season(clothing_pk,season),"
    "clothing_weather(clothing_pk,weather)"
)


def get_all_clothing(
    sort_by: str = "warmth",
    order: str = "asc",
    *,
    size: str | None = None,
    season: str | None = None,
    weather: str | None = None,
    family_id: str | None = None,
) -> list[dict[str, Any]]:
    allowed = {"warmth", "name", "type", "layer", "id"}
    sort_column = sort_by if sort_by in allowed else "warmth"
    if sort_column == "id":
        sort_column = "pk"
    sort_order = "asc" if order.lower() == "asc" else "desc"

    select = _CLOTHING_SELECT
    params = {
        "select": select,
        "order": f"{sort_column}.{sort_order}",
    }
    if size is not None:
        params["size"] = f"eq.{size}"
    if family_id is not None:
        params["family_id"] = f"eq.{UUID(family_id)}"
    if season is not None:
        select = select.replace(
            "clothing_season(season)",
            "clothing_season!inner(season)",
        )
        params["select"] = select
        params["clothing_season.season"] = f"eq.{season}"
    if weather is not None:
        select = select.replace(
            "clothing_weather(weather)",
            "clothing_weather!inner(weather)",
        )
        params["select"] = select
        params["clothing_weather.weather"] = f"eq.{weather}"

    rows = request_table("clothing", "GET", params=params)
    return [_row_to_dict(row) for row in rows]


def get_clothing_for(season: str, weather: str = "") -> list[dict[str, Any]]:
    return get_all_clothing(
        sort_by="warmth",
        order="desc",
        season=season,
        weather=weather or None,
    )


def recommend_clothing(
    temperature: float,
    precipitation_probability: float | None,
    rain: float | None,
    clothes: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    season = (
        "winter"
        if temperature <= 0
        else "autumn"
        if temperature < 10
        else "spring"
        if temperature < 20
        else "summer"
    )
    if temperature >= 20:
        layers = {"none", "shoe"}
    elif temperature >= 15:
        layers = {"light", "shoe"}
    elif temperature >= 10:
        layers = {"mid", "shoe"}
    elif temperature >= 5:
        layers = {"shell", "mid", "hat", "mittens", "shoe"}
    elif temperature >= 0:
        layers = {"shell", "mid", "hat", "mittens", "shoe", "wool"}
    elif temperature > -5:
        layers = {"mid", "shell", "hat", "mittens", "shoe"}
    else:
        layers = {"wool", "mid", "shell", "hat", "mittens", "shoe"}

    condition = None
    if precipitation_probability is not None and rain is not None:
        if precipitation_probability > 50:
            condition = "rain" if rain > 1 else "snow"

    matches = [
        item
        for item in clothes
        if item["layer"] in layers
        and season in item["season"]
        and (condition is None or condition in item["weather"])
    ]
    matches.sort(key=lambda item: len(item["season"]))

    by_type: dict[str, dict[str, Any]] = {}
    for item in matches:
        by_type.setdefault(item["type"], item)
    return list(by_type.values())


def get_clothing_by_id(pk: int) -> dict[str, Any] | None:
    rows = request_table(
        "clothing",
        "GET",
        params={
            "select": _CLOTHING_SELECT,
            "pk": f"eq.{pk}",
            "limit": "1",
        },
    )
    return _row_to_dict(rows[0]) if rows else None


def create_clothing(
    item: dict[str, Any],
    *,
    api_key: str | None = None,
) -> int:
    payload = _clothing_fields(item)
    rows = request_table(
        "clothing",
        "POST",
        params={"select": "pk"},
        payload=payload,
        prefer="return=representation",
        api_key=api_key,
    )
    pk = rows[0]["pk"]
    _replace_tags(
        pk,
        item.get("season", []),
        item.get("weather", []),
        api_key=api_key,
    )
    return pk


def update_clothing(item: dict[str, Any]) -> int:
    pk = item["pk"]
    request_table(
        "clothing",
        "POST",
        params={"on_conflict": "pk"},
        payload={**_clothing_fields(item), "pk": pk},
        prefer="resolution=merge-duplicates,return=minimal",
    )
    _replace_tags(pk, item.get("season", []), item.get("weather", []))
    return pk


def delete_clothing(pk: int) -> bool:
    rows = request_table(
        "clothing",
        "DELETE",
        params={"pk": f"eq.{pk}", "select": "pk"},
        prefer="return=representation",
    )
    return bool(rows)


def _replace_tags(
    pk: int,
    seasons: list[str],
    weather: list[str],
    *,
    api_key: str | None = None,
) -> None:
    for table, field in (
        ("clothing_season", "season"),
        ("clothing_weather", "weather"),
    ):
        request_table(
            table,
            "DELETE",
            params={"clothing_pk": f"eq.{pk}"},
            api_key=api_key,
        )
        values = seasons if field == "season" else weather
        if values:
            if field == "season":
                payload = [
                    _SEASON_INSERT_ADAPTER.dump_python(
                        _SEASON_INSERT_ADAPTER.validate_python(
                            {"clothing_pk": pk, "season": value}
                        ),
                        mode="json",
                    )
                    for value in values
                ]
            else:
                payload = [
                    _WEATHER_INSERT_ADAPTER.dump_python(
                        _WEATHER_INSERT_ADAPTER.validate_python(
                            {"clothing_pk": pk, "weather": value}
                        ),
                        mode="json",
                    )
                    for value in values
                ]
            request_table(
                table,
                "POST",
                payload=payload,
                api_key=api_key,
            )


def _clothing_fields(item: dict[str, Any]) -> dict[str, Any]:
    payload: PublicClothingInsert = {
        "name": item["name"],
        "type": item["type"],
        "layer": item["layer"],
        "warmth": item["warmth"],
        "size": str(item["size"]) if item.get("size") is not None else None,
        "size_system": item.get("size_system"),
        "family_id": (
            UUID(item["family_id"]) if item.get("family_id") is not None else None
        ),
    }
    return _CLOTHING_INSERT_ADAPTER.dump_python(
        _CLOTHING_INSERT_ADAPTER.validate_python(payload),
        mode="json",
    )


def _row_to_dict(row: dict[str, Any]) -> dict[str, Any]:
    clothing = PublicClothing.model_validate(row)
    result = clothing.model_dump(mode="json")
    result["id"] = result.pop("pk")
    result["season"] = [
        PublicClothingSeason.model_validate(tag).season
        for tag in row.get("clothing_season", [])
    ]
    result["weather"] = [
        PublicClothingWeather.model_validate(tag).weather
        for tag in row.get("clothing_weather", [])
    ]
    return result
