from collections.abc import Callable
from functools import wraps
import os
from typing import Any
from uuid import UUID

import requests
from dotenv import load_dotenv
from flask import current_app, g, jsonify, request

from utils.rate_limit import FixedWindowRateLimiter

load_dotenv()

_user_api_limiter = FixedWindowRateLimiter(limit=120, window_seconds=60)


def require_supabase_user(view: Callable[..., Any]) -> Callable[..., Any]:
    @wraps(view)
    def wrapped(*args: Any, **kwargs: Any) -> Any:
        scheme, separator, token = request.headers.get("Authorization", "").partition(" ")
        token = token.strip()
        if not separator or scheme.lower() != "bearer" or not token:
            return jsonify({"error": "A valid bearer token is required"}), 401

        supabase_url = (
            current_app.config.get("SUPABASE_URL")
            or os.getenv("SUPABASE_URL")
            or os.getenv("NEXT_PUBLIC_SUPABASE_URL")
        )
        publishable_key = (
            current_app.config.get("SUPABASE_PUBLISHABLE_KEY")
            or os.getenv("SUPABASE_PUBLISHABLE_KEY")
            or os.getenv("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY")
        )
        if not supabase_url or not publishable_key:
            current_app.logger.error("Supabase authentication is not configured")
            return jsonify({"error": "Authentication service is unavailable"}), 503

        try:
            response = requests.get(
                f"{supabase_url.rstrip('/')}/auth/v1/user",
                headers={
                    "apikey": publishable_key,
                    "Authorization": f"Bearer {token}",
                },
                timeout=5,
                allow_redirects=False,
            )
        except requests.RequestException:
            current_app.logger.exception("Could not verify Supabase access token")
            return jsonify({"error": "Authentication service is unavailable"}), 503

        if response.status_code in (401, 403):
            return jsonify({"error": "Invalid or expired access token"}), 401
        if response.status_code != 200:
            current_app.logger.error(
                "Supabase token verification returned status %s",
                response.status_code,
            )
            return jsonify({"error": "Authentication service is unavailable"}), 503

        try:
            user = response.json()
        except ValueError:
            user = None
        user_id = user.get("id") if isinstance(user, dict) else None
        if not isinstance(user_id, str):
            current_app.logger.error(
                "Supabase token verification response did not contain a user ID"
            )
            return jsonify({"error": "Authentication service is unavailable"}), 503
        try:
            g.supabase_user_id = str(UUID(user_id))
        except ValueError:
            current_app.logger.error(
                "Supabase token verification returned an invalid user ID"
            )
            return jsonify({"error": "Authentication service is unavailable"}), 503

        if not _user_api_limiter.allow(g.supabase_user_id):
            return (
                jsonify({"error": "Too many requests"}),
                429,
                {"Retry-After": "60"},
            )

        g.supabase_access_token = token
        return view(*args, **kwargs)

    return wrapped


def forward_optional_supabase_token(view: Callable[..., Any]) -> Callable[..., Any]:
    @wraps(view)
    def wrapped(*args: Any, **kwargs: Any) -> Any:
        authorization = request.headers.get("Authorization", "").strip()
        if not authorization:
            return view(*args, **kwargs)

        scheme, separator, token = authorization.partition(" ")
        token = token.strip()
        if not separator or scheme.lower() != "bearer" or not token:
            return jsonify({"error": "A valid bearer token is required"}), 401

        g.supabase_access_token = token
        return view(*args, **kwargs)

    return wrapped
