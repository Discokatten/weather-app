
import pytest

import server


def test_add_clothes(client):
    data = {
        "name": "Flygplansjacka", 
        "layer": "shell",
        "type": "jacket", 
        "warmth": 3,
        "season": [],
        "weather": []
    }
    response = client.post("/api/clothes", json=data)
    assert response.status_code == 201
    
    created_item = response.json["item"]
    assert "id" in created_item

    response = client.get("/api/clothes")
    assert response.status_code == 200
    assert created_item in response.json["clothes"]


def test_add_clothes_rejects_name_over_limit(client, mocker):
    create_clothing = mocker.patch("server.create_clothing")
    response = client.post(
        "/api/clothes",
        json={
            "name": "x" * 121,
            "layer": "shell",
            "type": "jacket",
            "warmth": 3,
        },
    )

    assert response.status_code == 422
    create_clothing.assert_not_called()


@pytest.mark.parametrize(
    ("payload", "status"),
    [
        ([], 400),
        (
            {
                "name": "Jacket",
                "layer": [],
                "type": "jacket",
                "warmth": 3,
            },
            422,
        ),
        (
            {
                "name": "Jacket",
                "layer": "shell",
                "type": [],
                "warmth": 3,
            },
            422,
        ),
        (
            {
                "name": "Jacket",
                "layer": "shell",
                "type": "jacket",
                "warmth": 3,
                "season": [[]],
            },
            422,
        ),
    ],
)
def test_add_clothes_rejects_malformed_json_values(
    client, mocker, payload, status
):
    create_clothing = mocker.patch("server.create_clothing")

    response = client.post("/api/clothes", json=payload)

    assert response.status_code == status
    create_clothing.assert_not_called()


def test_clothes_endpoint_rejects_non_object_json(client):
    response = client.post("/api/clothes", data="[", content_type="application/json")

    assert response.status_code == 400
    assert response.json == {"error": "Request body must be a JSON object"}


def test_get_one_item(client):
    data = {
        "name": "Flygplansjacka", 
        "layer": "shell",
        "type": "jacket", 
        "warmth": 3,
        "season": [],
        "weather": []
    }
    response = client.post("/api/clothes", json=data)
    assert response.status_code == 201
    
    # get new id from db
    new_id = response.json["item"]["id"]

    response = client.get(f"/api/clothes/{new_id}")
    assert response.status_code == 200
    
    expected_output = {
        **data,
        "id": new_id,
        "size": None,
        "size_system": None
    }
    assert response.json["clothes"] == expected_output

def test_update_clothing(client):
    initial_data = {
        "name": "Vintage Windbreaker",
        "layer": "shell",
        "type": "jacket",
        "warmth": 2,
        "season": ["spring"],
        "weather": ["rain"]
    }
    post_response = client.post("/api/clothes", json=initial_data)
    assert post_response.status_code == 201
    
    new_id = post_response.json["item"]["id"]

    updated_data = {
        **initial_data,
        "name": "Flygplansjacka Pro",
        "warmth": 4,
        "season": ["winter"],
        "weather": ["snow", "wind"]
    }

    put_response = client.put(f"/api/clothes/{new_id}", json=updated_data)
    assert put_response.status_code == 200
    assert put_response.json["message"] == "updated"

    get_response = client.get(f"/api/clothes/{new_id}")
    assert get_response.status_code == 200
    
    returned_data = get_response.json["clothes"]
    
    assert returned_data["id"] == new_id
    assert returned_data["name"] == "Flygplansjacka Pro"
    assert returned_data["warmth"] == 4
    assert "snow" in returned_data["weather"]
    # confirm old data is gone
    assert "rain" not in returned_data["weather"] 


def test_get_all_items(client):
            response = client.get("/api/clothes")
            assert response.status_code == 200
            assert "clothes" in response.json
            assert isinstance(response.json["clothes"], list)


def test_get_clothes_filters_by_size_season_and_weather(client):
    matching = {
        "name": "Rain jacket",
        "layer": "shell",
        "type": "jacket",
        "warmth": 2,
        "size": "M",
        "size_system": "alpha",
        "season": ["spring"],
        "weather": ["rain"],
    }
    non_matching = {
        **matching,
        "name": "Summer jacket",
        "season": ["summer"],
    }
    client.post("/api/clothes", json=matching)
    client.post("/api/clothes", json=non_matching)

    response = client.get("/api/clothes?size=M&season=spring&weather=rain")

    assert response.status_code == 200
    assert [item["name"] for item in response.json["clothes"]] == ["Rain jacket"]


def test_clothing_recommendations_filter_in_backend(client, monkeypatch):
    clothes = [
        {
            "id": 1,
            "name": "Broad rain coat",
            "type": "jacket",
            "layer": "shell",
            "warmth": 4,
            "season": ["winter", "spring"],
            "weather": ["rain"],
        },
        {
            "id": 2,
            "name": "Winter rain coat",
            "type": "jacket",
            "layer": "shell",
            "warmth": 2,
            "season": ["winter"],
            "weather": ["rain"],
        },
        {
            "id": 3,
            "name": "Rain shoes",
            "type": "shoe",
            "layer": "shoe",
            "warmth": 1,
            "season": ["winter"],
            "weather": ["rain"],
        },
        {
            "id": 4,
            "name": "Snow coat",
            "type": "pants",
            "layer": "mid",
            "warmth": 2,
            "season": ["winter"],
            "weather": ["snow"],
        },
    ]
    monkeypatch.setattr(server, "get_all_clothing", lambda **kwargs: clothes)

    response = client.get(
        "/api/clothes/recommendations"
        "?temperature=-2&precipitation_probability=80&rain=2"
    )

    assert response.status_code == 200
    assert [item["name"] for item in response.json["clothes"]] == [
        "Winter rain coat",
        "Rain shoes",
    ]


def test_clothing_recommendations_reject_invalid_weather_values(client):
    response = client.get("/api/clothes/recommendations?temperature=NaN")

    assert response.status_code == 400