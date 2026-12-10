"""Separate, isolated Administrator authentication and dashboard routes."""

from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for

from database import get_db_connection
from security import admin_required, verify_password

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def _conn():
    return get_db_connection(current_app.config.get("DATABASE"))


@admin_bp.route("/login", methods=["GET", "POST"])
def admin_login():
    """Administrator login isolated from normal learner sessions."""
    if session.get("admin_id"):
        return redirect(url_for("admin.admin_dashboard"))

    error = None
    email_val = ""
    if request.method == "POST":
        email_val = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""

        conn = _conn()
        try:
            admin = conn.execute(
                "SELECT * FROM admins WHERE LOWER(email) = LOWER(?)",
                (email_val,),
            ).fetchone()
        finally:
            conn.close()

        if not admin or not verify_password(admin["password_hash"], password):
            error = "Invalid administrator email or password."
        else:
            session["admin_id"] = admin["id"]
            session["admin_name"] = admin["name"]
            return redirect(url_for("admin.admin_dashboard"))

    return render_template("admin_login.html", email_val=email_val, error=error)


@admin_bp.route("/")
@admin_required
def admin_dashboard():
    """Protected administrator overview of learners, completions, assessments, and certificates."""
    conn = _conn()
    try:
        total_learners = conn.execute("SELECT COUNT(*) AS cnt FROM learners WHERE is_guest = 0").fetchone()["cnt"]
        total_completions = conn.execute(
            """
            SELECT COUNT(*) AS cnt FROM lesson_progress lp
            JOIN learners l ON l.id = lp.learner_id
            WHERE l.is_guest = 0 AND lp.completed = 1
            """
        ).fetchone()["cnt"]
        total_assessments = conn.execute("SELECT COUNT(*) AS cnt FROM assessment_attempts").fetchone()["cnt"]
        total_certificates = conn.execute("SELECT COUNT(*) AS cnt FROM certificates").fetchone()["cnt"]

        learners = conn.execute(
            """
            SELECT l.id, l.name, l.email, l.language, l.created_at,
                   COUNT(DISTINCT CASE WHEN lp.completed = 1 THEN lp.lesson_id END) AS completed_lessons,
                   MAX(aa.percentage) AS best_assessment,
                   c.certificate_id
            FROM learners l
            LEFT JOIN lesson_progress lp ON lp.learner_id = l.id
            LEFT JOIN assessment_attempts aa ON aa.learner_id = l.id
            LEFT JOIN certificates c ON c.learner_id = l.id
            WHERE l.is_guest = 0
            GROUP BY l.id
            ORDER BY l.created_at DESC
            LIMIT 50
            """
        ).fetchall()

        certificates = conn.execute(
            """
            SELECT certificate_id, student_name, course_name, final_score, issued_at
            FROM certificates
            ORDER BY issued_at DESC
            LIMIT 25
            """
        ).fetchall()
    finally:
        conn.close()

    return render_template(
        "admin_dashboard.html",
        admin_name=session.get("admin_name", "Administrator"),
        stats={
            "total_learners": total_learners,
            "total_completions": total_completions,
            "total_assessments": total_assessments,
            "total_certificates": total_certificates,
        },
        learners=[dict(r) for r in learners],
        certificates=[dict(r) for r in certificates],
    )


@admin_bp.route("/logout", methods=["POST"])
def admin_logout():
    """Clear only the administrator session without touching learner session state."""
    session.pop("admin_id", None)
    session.pop("admin_name", None)
    flash("Administrator signed out safely.", "info")
    return redirect(url_for("admin.admin_login"))
