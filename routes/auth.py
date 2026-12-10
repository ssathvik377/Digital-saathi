"""Authentication routes (Combined Login/Register gateway, Forgot Password, Logout)."""

from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for

from database import get_db_connection
from i18n import SUPPORTED_LANGUAGES, get_ui, normalize_language
from security import (
    hash_password,
    is_safe_redirect_url,
    validate_email,
    validate_mobile,
    verify_password,
)

auth_bp = Blueprint("auth", __name__)


def _conn():
    return get_db_connection(current_app.config.get("DATABASE"))


def _current_ui_lang():
    return normalize_language(session.get("guest_language", "en"))


def render_auth_gateway(
    active_tab="login",
    login_email="",
    remember_checked=False,
    next_url="",
    login_errors=None,
    reg_form_data=None,
    reg_errors=None,
):
    """Render the unified two-section Login/Register gateway page."""
    lang = _current_ui_lang()
    if reg_form_data is None:
        reg_form_data = {
            "full_name": "",
            "email": "",
            "mobile": "",
            "preferred_language": lang,
        }
    return render_template(
        "auth_gateway.html",
        active_tab=active_tab,
        login_email=login_email,
        remember_checked=remember_checked,
        next_url=next_url,
        login_errors=login_errors or [],
        reg_form_data=reg_form_data,
        reg_errors=reg_errors or [],
        languages=SUPPORTED_LANGUAGES,
        active_nav=active_tab,
    )


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """Accessible registration endpoint inside the unified Auth gateway."""
    if session.get("auth_user_id"):
        return redirect(url_for("main.index"))

    ui = get_ui(_current_ui_lang())
    form_data = {
        "full_name": "",
        "email": "",
        "mobile": "",
        "preferred_language": _current_ui_lang(),
    }
    errors = []

    if request.method == "POST":
        full_name = (request.form.get("full_name") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        mobile = (request.form.get("mobile") or "").strip()
        password = request.form.get("password") or ""
        confirm_password = request.form.get("confirm_password") or ""
        preferred_language = normalize_language(request.form.get("preferred_language"))

        form_data = {
            "full_name": full_name,
            "email": email,
            "mobile": mobile,
            "preferred_language": preferred_language,
        }
        ui = get_ui(preferred_language)

        if len(full_name) < 2:
            errors.append(ui["err_name_required"])
        if not validate_email(email):
            errors.append(ui["err_email_invalid"])
        if not validate_mobile(mobile):
            errors.append(ui["err_mobile_invalid"])
        if len(password) < 6:
            errors.append(ui["err_password_short"])
        elif password != confirm_password:
            errors.append(ui["err_password_mismatch"])

        conn = _conn()
        try:
            if not errors:
                existing = conn.execute(
                    "SELECT id FROM learners WHERE LOWER(email) = LOWER(?)",
                    (email,),
                ).fetchone()
                if existing:
                    errors.append(ui["err_email_exists"])

            if not errors:
                conn.execute(
                    """
                    INSERT INTO learners (
                        name, email, mobile, password_hash, font_scale,
                        high_contrast, speech_rate, language, voice_language, is_guest
                    )
                    VALUES (?, ?, ?, ?, 'normal', 0, 0.9, ?, ?, 0)
                    """,
                    (
                        full_name[:60],
                        email,
                        mobile[:20] if mobile else None,
                        hash_password(password),
                        preferred_language,
                        preferred_language,
                    ),
                )
                conn.commit()
                session["guest_language"] = preferred_language
                session["guest_voice_language"] = preferred_language
                flash(ui["register_success_msg"], "success")
                return redirect(url_for("auth.login"))
        finally:
            conn.close()

    return render_auth_gateway(
        active_tab="register",
        reg_form_data=form_data,
        reg_errors=errors,
    )


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Accessible login endpoint inside the unified Auth gateway."""
    if session.get("auth_user_id"):
        return redirect(url_for("main.index"))

    ui = get_ui(_current_ui_lang())
    email_val = ""
    remember_checked = False
    errors = []

    if request.method == "POST":
        email_val = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        remember_checked = bool(request.form.get("remember_me"))

        if not validate_email(email_val) or not password:
            errors.append(ui["err_login_failed"])
        else:
            conn = _conn()
            try:
                user = conn.execute(
                    "SELECT * FROM learners WHERE LOWER(email) = LOWER(?) AND is_guest = 0",
                    (email_val,),
                ).fetchone()
            finally:
                conn.close()

            if not user or not verify_password(user["password_hash"], password):
                errors.append(ui["err_login_failed"])
            else:
                session.permanent = remember_checked
                session["auth_user_id"] = user["id"]
                session["learner_id"] = user["id"]
                session["guest_language"] = normalize_language(user["language"])
                session["guest_voice_language"] = normalize_language(user["voice_language"] or user["language"])

                next_url = request.args.get("next") or request.form.get("next")
                if is_safe_redirect_url(next_url):
                    return redirect(next_url)
                return redirect(url_for("main.index"))

    return render_auth_gateway(
        active_tab="login",
        login_email=email_val,
        remember_checked=remember_checked,
        next_url=request.args.get("next", ""),
        login_errors=errors,
    )


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    """Verify registered email and full name to securely reset a forgotten password."""
    ui = get_ui(_current_ui_lang())
    errors = []
    form_data = {"email": "", "full_name": ""}

    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        full_name = (request.form.get("full_name") or "").strip()
        new_password = request.form.get("new_password") or ""
        confirm_password = request.form.get("confirm_password") or ""
        form_data = {"email": email, "full_name": full_name}

        if not validate_email(email) or len(full_name) < 2:
            errors.append(ui["err_reset_not_found"])
        elif len(new_password) < 6:
            errors.append(ui["err_password_short"])
        elif new_password != confirm_password:
            errors.append(ui["err_password_mismatch"])
        else:
            conn = _conn()
            try:
                user = conn.execute(
                    "SELECT id, language FROM learners WHERE LOWER(email) = LOWER(?) AND LOWER(name) = LOWER(?) AND is_guest = 0",
                    (email, full_name),
                ).fetchone()
                if not user:
                    errors.append(ui["err_reset_not_found"])
                else:
                    conn.execute(
                        "UPDATE learners SET password_hash = ? WHERE id = ?",
                        (hash_password(new_password), user["id"]),
                    )
                    conn.commit()
                    flash(get_ui(user["language"])["password_reset_success"], "success")
                    return redirect(url_for("auth.login"))
            finally:
                conn.close()

    return render_template(
        "forgot_password.html",
        form_data=form_data,
        errors=errors,
        active_nav="login",
    )


@auth_bp.route("/logout", methods=["POST"])
def logout():
    """Clear authenticated user session securely and return to Login page."""
    lang = _current_ui_lang()
    session.pop("auth_user_id", None)
    session["learner_id"] = 1
    session.permanent = False
    flash(get_ui(lang)["logout_success_msg"], "info")
    return redirect(url_for("auth.login"))
