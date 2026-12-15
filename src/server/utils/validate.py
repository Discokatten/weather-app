from utils.consts import (
    REQUIRED_FIELDS,
    VALID_TYPES,
    VALID_LAYERS,
    VALID_SEASONS,
    VALID_WEATHER,
    VALID_SIZE_SYSTEMS,
    VALID_ALPHA_SIZES,
    MAX_CLOTHING_NAME_LENGTH,
)


def validate_item(data: object) -> list[str]:
    if not isinstance(data, dict):
        return ["Request body must be a JSON object"]

    errors = []

    # Required fields
    for field in REQUIRED_FIELDS:
        if field not in data:
            errors.append(f"Missing field: {field}")
    if errors:
        return errors
    

    name = data["name"]
    if not isinstance(name, str) or not name.strip():
        errors.append("name can't be empty")
    elif len(name.strip()) > MAX_CLOTHING_NAME_LENGTH:
        errors.append(
            f"name must be {MAX_CLOTHING_NAME_LENGTH} characters or fewer"
        )

    if not isinstance(data["type"], str) or data["type"] not in VALID_TYPES:
        errors.append(f"type must be one of {sorted(VALID_TYPES)}")

    if not isinstance(data["layer"], str) or data["layer"] not in VALID_LAYERS:
        errors.append(f"layer must be one of {sorted(VALID_LAYERS)}")

    try:
        w = int(data["warmth"])
        if not 0 <= w <= 4:
            errors.append("warmth must be between 0 and 4")
    except (ValueError, TypeError):
        errors.append("warmth must be a number")

    if not isinstance(data.get("season"), list):
        errors.append("season must be a list")
    elif len(data["season"]) > len(VALID_SEASONS):
        errors.append("season contains too many values")
    else:
        bad = [
            s for s in data["season"]
            if not isinstance(s, str) or s not in VALID_SEASONS
        ]
        if bad:
            errors.append("season contains an invalid value")

    if not isinstance(data.get("weather"), list):
        errors.append("weather must be a list")
    elif len(data["weather"]) > len(VALID_WEATHER):
        errors.append("weather contains too many values")
    else:
        bad = [
            weather for weather in data["weather"]
            if not isinstance(weather, str) or weather not in VALID_WEATHER
        ]
        if bad:
            errors.append("weather contains an invalid value")

# Om size saknas eller är None — ingen validering av size_system
    if "size" in data and data["size"] is not None:
        size = data["size"]
        size_system = data.get("size_system")
        if not isinstance(size, (str, int)) or isinstance(size, bool):
            errors.append("size must be a string or integer")
        elif len(str(size)) > 10:
            errors.append("size must be 10 characters or fewer")

        if not isinstance(size_system, str) or size_system not in VALID_SIZE_SYSTEMS:
            errors.append(f"size_system must be one of {sorted(VALID_SIZE_SYSTEMS)}")
        elif size_system == "alpha":
            if not isinstance(size, str) or size not in VALID_ALPHA_SIZES:
                errors.append(f"size must be one of {sorted(VALID_ALPHA_SIZES)}")
        elif size_system == "numeric":
            try:
                int(size)
            except (ValueError, TypeError):
                errors.append("numeric size must be a number")

    return errors