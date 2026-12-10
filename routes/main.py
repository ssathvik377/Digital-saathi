"""HTML page routes for Digital Saathi (Auth-first entry & protected learning portal)."""

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    send_file,
    session,
    url_for,
)

from certificate_service import (
    evaluate_certificate_eligibility,
    generate_certificate_pdf,
    issue_or_get_certificate,
)
from database import get_db_connection
from i18n import get_ui, normalize_language
from i18n.assessment import get_assessment_questions
from routes.auth import render_auth_gateway
from security import login_required, validate_mobile
from services import (
    get_daily_tip,
    get_learner,
    get_lesson_video,
    get_localized_glossary,
    get_modules_with_progress,
    get_next_recommended_lesson,
    get_progress_summary,
    parse_lesson_row,
)

main_bp = Blueprint("main", __name__)


def _conn():
    return get_db_connection(current_app.config.get("DATABASE"))


def _active_learner(conn):
    auth_user_id = session.get("auth_user_id")
    if auth_user_id:
        learner = get_learner(conn, auth_user_id)
        if not learner.get("is_guest"):
            session["learner_id"] = learner["id"]
            return learner
        session.pop("auth_user_id", None)

    learner_id = session.get("learner_id", 1)
    learner = get_learner(conn, learner_id)
    if session.get("guest_language"):
        learner["language"] = normalize_language(session["guest_language"])
    if session.get("guest_voice_language"):
        learner["voice_language"] = normalize_language(session["guest_voice_language"])
    session["learner_id"] = learner["id"]
    return learner


@main_bp.route("/set-language/<lang_code>")
def set_language_route(lang_code):
    """Switch active UI & default voice language without touching learning progress."""
    lang = normalize_language(lang_code)
    session["guest_language"] = lang
    session["guest_voice_language"] = lang

    conn = _conn()
    try:
        learner = _active_learner(conn)
        conn.execute(
            "UPDATE learners SET language = ?, voice_language = ? WHERE id = ?",
            (lang, lang, learner["id"]),
        )
        conn.commit()
    finally:
        conn.close()

    next_url = request.referrer or url_for("main.index")
    return redirect(next_url)


@main_bp.route("/")
def index():
    """Entry route: shows combined Login/Register page to guests, or main Homepage after login."""
    if not session.get("auth_user_id"):
        return render_auth_gateway(active_tab="login")

    conn = _conn()
    try:
        learner = _active_learner(conn)
        lang = learner["language"]
        modules = get_modules_with_progress(conn, learner["id"], lang=lang)
        next_lesson = get_next_recommended_lesson(conn, learner["id"], lang=lang)
        summary = get_progress_summary(conn, learner["id"], lang=lang)
        daily_tip = get_daily_tip(lang=lang)
        eligibility = evaluate_certificate_eligibility(conn, learner["id"])
        if eligibility["eligible"] and not eligibility["certificate"]:
            _cert, eligibility = issue_or_get_certificate(conn, learner["id"])
    finally:
        conn.close()

    return render_template(
        "index.html",
        modules=modules,
        next_lesson=next_lesson,
        summary=summary,
        daily_tip=daily_tip,
        eligibility=eligibility,
        active_nav="home",
    )


@main_bp.route("/dashboard")
@login_required
def dashboard():
    """Protected personal user dashboard showing profile, category completion, quizzes, and certificate."""
    conn = _conn()
    try:
        learner = _active_learner(conn)
        lang = learner["language"]
        modules = get_modules_with_progress(conn, learner["id"], lang=lang)
        next_lesson = get_next_recommended_lesson(conn, learner["id"], lang=lang)
        summary = get_progress_summary(conn, learner["id"], lang=lang)
        eligibility = evaluate_certificate_eligibility(conn, learner["id"])
        if eligibility["eligible"] and not eligibility["certificate"]:
            _cert, eligibility = issue_or_get_certificate(conn, learner["id"])
    finally:
        conn.close()

    return render_template(
        "dashboard.html",
        modules=modules,
        next_lesson=next_lesson,
        summary=summary,
        eligibility=eligibility,
        active_nav="progress",
    )


@main_bp.route("/lessons")
@login_required
def lessons_catalog():
    """All 6 learning categories and lessons on one clear, easy-to-scan page."""
    conn = _conn()
    try:
        learner = _active_learner(conn)
        modules = get_modules_with_progress(conn, learner["id"], lang=learner["language"])
    finally:
        conn.close()

    return render_template("lessons.html", modules=modules, active_nav="lessons")


@main_bp.route("/module/<slug>")
@login_required
def module_detail(slug):
    """Module detail page listing all lessons inside one topic."""
    conn = _conn()
    try:
        learner = _active_learner(conn)
        modules = get_modules_with_progress(conn, learner["id"], lang=learner["language"])
        module = next((m for m in modules if m["slug"] == slug), None)
    finally:
        conn.close()

    if not module:
        abort(404)

    return render_template("module.html", module=module, active_nav="lessons")


@main_bp.route("/lesson/<slug>")
@login_required
def lesson_view(slug):
    """Interactive step-by-step lesson page with simulator, multilingual audio, and gentle quiz."""
    conn = _conn()
    try:
        learner = _active_learner(conn)
        row = conn.execute(
            """
            SELECT l.*, m.slug AS module_slug, m.title AS module_title, m.icon AS module_icon
            FROM lessons l
            JOIN modules m ON m.id = l.module_id
            WHERE l.slug = ?
            """,
            (slug,),
        ).fetchone()
        if not row:
            abort(404)

        lesson = parse_lesson_row(row, lang=learner["language"])
        progress = conn.execute(
            "SELECT completed, last_step FROM lesson_progress WHERE learner_id = ? AND lesson_id = ?",
            (learner["id"], lesson["id"]),
        ).fetchone()
        lesson["completed"] = bool(progress["completed"]) if progress else False
        lesson["last_step"] = progress["last_step"] if progress else 0
        req_video_lang = normalize_language(request.args.get("video_lang") or learner["language"])
        lesson_video = get_lesson_video(conn, lesson["id"], lang=req_video_lang, ui_lang=learner["language"])
    finally:
        conn.close()

    return render_template("lesson.html", lesson=lesson, lesson_video=lesson_video, active_nav="lessons")


@main_bp.route("/practice")
@login_required
def practice_page():
    """Online Safety & Scam Shield checker and India helplines."""
    return render_template("practice.html", active_nav="practice")


@main_bp.route("/progress")
@login_required
def progress_page():
    """Dedicated My Progress page with lessons, categories, quizzes, Chart.js, and certificate eligibility."""
    conn = _conn()
    try:
        learner = _active_learner(conn)
        lang = learner["language"]
        modules = get_modules_with_progress(conn, learner["id"], lang=lang)
        summary = get_progress_summary(conn, learner["id"], lang=lang)
        eligibility = evaluate_certificate_eligibility(conn, learner["id"])
        if eligibility["eligible"] and not eligibility["certificate"]:
            _cert, eligibility = issue_or_get_certificate(conn, learner["id"])
    finally:
        conn.close()

    return render_template(
        "progress.html",
        summary=summary,
        modules=modules,
        eligibility=eligibility,
        active_nav="progress",
    )


@main_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile_page():
    """Authenticated User Profile page with Edit Profile and own progress/certificate summary."""
    conn = _conn()
    try:
        learner = _active_learner(conn)
        ui = get_ui(learner["language"])
        errors = []

        if request.method == "POST":
            full_name = (request.form.get("full_name") or "").strip()
            mobile = (request.form.get("mobile") or "").strip()
            preferred_language = normalize_language(request.form.get("preferred_language"))

            if len(full_name) < 2:
                errors.append(ui["err_name_required"])
            if not validate_mobile(mobile):
                errors.append(ui["err_mobile_invalid"])

            if not errors:
                conn.execute(
                    """
                    UPDATE learners
                    SET name = ?, mobile = ?, language = ?, voice_language = ?
                    WHERE id = ?
                    """,
                    (
                        full_name[:60],
                        mobile[:20] if mobile else None,
                        preferred_language,
                        preferred_language,
                        learner["id"],
                    ),
                )
                conn.commit()
                session["guest_language"] = preferred_language
                session["guest_voice_language"] = preferred_language
                flash(get_ui(preferred_language)["profile_saved_msg"], "success")
                return redirect(url_for("main.profile_page"))

        summary = get_progress_summary(conn, learner["id"], lang=learner["language"])
        eligibility = evaluate_certificate_eligibility(conn, learner["id"])
    finally:
        conn.close()

    return render_template(
        "profile.html",
        summary=summary,
        eligibility=eligibility,
        errors=errors,
        active_nav="profile",
    )


@main_bp.route("/help")
@login_required
def help_page():
    """Senior-friendly Help page with step-by-step portal guide, helplines, and glossary link."""
    return render_template("help.html", active_nav="help")


@main_bp.route("/voice")
@login_required
def voice_page():
    """Dedicated modern AI-style multilingual Voice Assistant page."""
    return render_template("voice.html", active_nav="voice")


@main_bp.route("/glossary")
@login_required
def glossary_page():
    """Plain-language tech words dictionary with listen-aloud buttons."""
    conn = _conn()
    try:
        learner = _active_learner(conn)
        terms = get_localized_glossary(conn, lang=learner["language"])
    finally:
        conn.close()

    return render_template("glossary.html", terms=terms, active_nav="help")


@main_bp.route("/assessment")
@login_required
def assessment_page():
    """Protected Final Digital Literacy Assessment (12 questions from all 6 categories)."""
    conn = _conn()
    try:
        learner = _active_learner(conn)
        questions = get_assessment_questions(learner["language"])
        eligibility = evaluate_certificate_eligibility(conn, learner["id"])
    finally:
        conn.close()

    return render_template(
        "assessment.html",
        questions=questions,
        eligibility=eligibility,
        active_nav="progress",
    )


@main_bp.route("/certificate/download")
@main_bp.route("/certificate/download/<download_token>")
@login_required
def download_certificate(download_token=None):
    """Secure PDF certificate download with server-side ownership & eligibility checks."""
    conn = _conn()
    try:
        learner = _active_learner(conn)
        if download_token:
            token_cert = conn.execute(
                "SELECT learner_id FROM certificates WHERE download_token = ?",
                (download_token,),
            ).fetchone()
            if not token_cert or token_cert["learner_id"] != learner["id"]:
                abort(403)

        cert, status = issue_or_get_certificate(conn, learner["id"])
        if not status["eligible"] or not cert:
            abort(403)
    finally:
        conn.close()

    verify_url = url_for("main.verify_certificate", cert_id=cert["certificate_id"], _external=True)
    pdf_buf = generate_certificate_pdf(cert, verify_url)
    return send_file(
        pdf_buf,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"Digital_Saathi_Certificate_{cert['certificate_id']}.pdf",
    )


@main_bp.route("/verify")
@main_bp.route("/verify/<cert_id>")
def verify_certificate(cert_id=None):
    """Public certificate authenticity verification page (no private user details exposed)."""
    query_id = (cert_id or request.args.get("cert_id") or "").strip().upper()
    record = None
    searched = bool(query_id)

    if query_id:
        conn = _conn()
        try:
            row = conn.execute(
                """
                SELECT certificate_id, student_name, course_name, issued_at
                FROM certificates
                WHERE UPPER(certificate_id) = ?
                """,
                (query_id,),
            ).fetchone()
            if row:
                record = dict(row)
        finally:
            conn.close()

    return render_template(
        "verify.html",
        query_id=query_id,
        searched=searched,
        record=record,
        active_nav="verify",
    )
