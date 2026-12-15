import os
from typing import Any

import requests
from flask import current_app, g, has_app_context, has_request_context


class SupabaseApiError(Exception):
    def __init__(self, message: str, status_code: int = 502):
        super().__init__(message)
        self.status_code = status_code


def request_table(
    table: str,
    method: str,
    *,
    params: dict[str, str] | None = None,
    payload: Any = None,
    prefer: str | None = None,
    api_key: str | None = None,
) -> Any:
    supabase_url = _config_value("SUPABASE_URL", "NEXT_PUBLIC_SUPABASE_URL")
    key = api_key or _config_value(
        "SUPABASE_PUBLISHABLE_KEY",
        "NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY",
    )
    if not supabase_url or not key:
        raise SupabaseApiError("Supabase API is not configured", 503)

    headers = {
        "apikey": key,
        "Accept": "application/json",
    }
    if has_request_context():
        token = getattr(g, "supabase_access_token", None)
        if token:
            headers["Authorization"] = f"Bearer {token}"
    if payload is not None:
        headers["Content-Type"] = "application/json"
    if prefer:
        headers["Prefer"] = prefer

    try:
        response = requests.request(
            method,
            f"{supabase_url.rstrip('/')}/rest/v1/{table}",
            headers=headers,
            params=params,
            json=payload,
            timeout=5,
            allow_redirects=False,
        )
    except requests.RequestException as error:
        _log_error(f"Supabase REST request failed for {table}")
        raise SupabaseApiError("Supabase API is unavailable", 503) from error

    if not response.ok:
        error_code = "unknown"
        try:
            error_payload = response.json()
        except ValueError:
            error_payload = None
        if (
            isinstance(error_payload, dict)
            and isinstance(error_payload.get("code"), str)
            and error_payload["code"].isalnum()
        ):
            error_code = error_payload["code"]

        _log_error(
            "Supabase REST request for %s returned status %s (code %s)",
            table,
            response.status_code,
            error_code,
        )
        status = response.status_code
        if status not in {400, 401, 403, 404, 409, 422}:
            status = 502
        raise SupabaseApiError("Supabase database request failed", status)

    if not response.content:
        return None
    return response.json()


def _config_value(*names: str) -> str | None:
    for name in names:
        value = current_app.config.get(name) if has_app_context() else None
        value = value or os.getenv(name)
        if value:
            return value
    return None


def _log_error(message: str, *args: Any) -> None:
    if has_app_context():
        current_app.logger.error(message, *args)
