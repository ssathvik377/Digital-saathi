"""Authentication, input validation, CSRF protection, and authorization helpers."""

import hmac
import re
import secrets
from functools import wraps
from urllib.parse import urlparse

from flask import abort, jsonify, redirect, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MOBILE_REGEX = re.compile(r"^\+?[0-9\s\-]{8,15}$")


def hash_password(password):
    """Hash a plaintext password using Werkzeug's PBKDF2-SHA256 implementation."""
    return generate_password_hash(password, method="pbkdf2:sha256", salt_length=16)


def verify_password(password_hash, password):
    """Verify a plaintext password against a stored password hash."""
    if not password_hash or not password:
        return False
    return check_password_hash(password_hash, password)


def generate_csrf_token():
    """Return or create a per-session cryptographic CSRF token."""
    token = session.get("_csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


def validate_csrf_token():
    """Validate submitted CSRF token from headers or form fields against the session."""
    session_token = session.get("_csrf_token")
    submitted = (
        request.headers.get("X-CSRFToken")
        or request.headers.get("X-CSRF-Token")
        or request.form.get("_csrf_token")
    )
    if not session_token or not submitted:
        return False
    return hmac.compare_digest(str(session_token), str(submitted))


def require_csrf():
    """Abort with 400/403 if a state-changing request fails CSRF validation."""
    if request.method in ("POST", "PUT", "PATCH", "DELETE"):
        if not validate_csrf_token():
            if request.path.startswith("/api/"):
                return jsonify({"error": "Security token expired or missing. Please refresh the page."}), 403
            abort(403)
    return None


def is_safe_redirect_url(target):
    """Allow only relative local redirect paths to prevent open redirects."""
    if not target:
        return False
    parsed = urlparse(target)
    return not parsed.scheme and not parsed.netloc and target.startswith("/") and not target.startswith("//")


def validate_email(email):
    return bool(email and EMAIL_REGEX.match(email.strip()))


def validate_mobile(mobile):
    if not mobile or not mobile.strip():
        return True
    digits = re.sub(r"\D", "", mobile)
    return bool(MOBILE_REGEX.match(mobile.strip()) and 10 <= len(digits) <= 15)


def login_required(view_func):
    """Ensure the visitor has an authenticated user session before accessing protected views."""
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not session.get("auth_user_id"):
            if request.path.startswith("/api/"):
                return jsonify({"error": "Authentication required", "login_url": url_for("auth.login")}), 401
            return redirect(url_for("auth.login", next=request.full_path.rstrip("?")))
        return view_func(*args, **kwargs)

    return wrapped


def admin_required(view_func):
    """Ensure an isolated administrator session exists before accessing admin views."""
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not session.get("admin_id"):
            return redirect(url_for("admin.admin_login"))
        return view_func(*args, **kwargs)

    return wrapped
