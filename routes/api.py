"""JSON REST API routes for preferences, multilingual settings, progress, quizzes, assessment, and voice."""

from datetime import date
import json

from flask import Blueprint, Response, current_app, jsonify, request, session, url_for

from certificate_service import PASSING_SCORE_PCT, issue_or_get_certificate
from database import get_db_connection
from i18n import get_ui, normalize_language
from i18n.assessment import ASSESSMENT_STRUCTURE, get_assessment_questions
from security import login_required
from services import (
    analyze_scam_message,
    get_learner,
    get_lesson_video,
    get_progress_summary,
    interpret_voice_command,
    parse_lesson_row,
)
from tts_service import NEURAL_VOICES, is_neural_tts_available, synthesize_speech

api_bp = Blueprint("api", __name__, url_prefix="/api")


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


@api_bp.route("/profile", methods=["GET", "POST"])
def profile():
    """Get or update learner accessibility preferences and language selection."""
    conn = _conn()
    try:
        learner = _active_learner(conn)
        if request.method == "GET":
            safe = {
                "id": learner["id"],
                "name": learner["name"],
                "font_scale": learner["font_scale"],
                "high_contrast": learner["high_contrast"],
                "speech_rate": learner["speech_rate"],
                "language": learner["language"],
                "voice_language": learner["voice_language"],
                "is_authenticated": bool(session.get("auth_user_id")),
            }
            return jsonify(safe)

        data = request.get_json(silent=True) or {}

        # Guests can update their display name on-page; authenticated users keep their verified account
        new_name = learner["name"]
        if not session.get("auth_user_id") and "name" in data and str(data["name"]).strip():
            new_name = str(data["name"]).strip()[:60]

        font_scale = data.get("font_scale", learner["font_scale"])
        if font_scale not in ("normal", "large", "xlarge"):
            font_scale = learner["font_scale"]

        high_contrast = int(bool(data.get("high_contrast", learner["high_contrast"])))

        try:
            speech_rate = float(data.get("speech_rate", learner["speech_rate"]))
            speech_rate = max(0.65, min(1.2, speech_rate))
        except (TypeError, ValueError):
            speech_rate = learner["speech_rate"]

        language = normalize_language(data.get("language", learner["language"]))
        if "voice_language" in data:
            voice_language = normalize_language(data.get("voice_language"))
        elif "language" in data and data.get("sync_voice", True):
            voice_language = language
        else:
            voice_language = normalize_language(learner["voice_language"])

        if not session.get("auth_user_id"):
            session["guest_language"] = language
            session["guest_voice_language"] = voice_language

        conn.execute(
            """
            UPDATE learners
            SET name = ?, font_scale = ?, high_contrast = ?, speech_rate = ?, language = ?, voice_language = ?
            WHERE id = ?
            """,
            (new_name, font_scale, high_contrast, speech_rate, language, voice_language, learner["id"]),
        )
        conn.commit()
        updated = get_learner(conn, learner["id"])
        return jsonify(
            {
                "id": updated["id"],
                "name": updated["name"],
                "font_scale": updated["font_scale"],
                "high_contrast": updated["high_contrast"],
                "speech_rate": updated["speech_rate"],
                "language": updated["language"],
                "voice_language": updated["voice_language"],
                "is_authenticated": bool(session.get("auth_user_id")),
            }
        )
    finally:
        conn.close()


@api_bp.route("/progress/lesson", methods=["POST"])
@login_required
def update_lesson_progress():
    """Save lesson step progress or mark a lesson as completed."""
    data = request.get_json(silent=True) or {}
    lesson_id = data.get("lesson_id")
    completed = 1 if data.get("completed") else 0
    last_step = int(data.get("last_step", 0) or 0)

    if not lesson_id:
        return jsonify({"error": "lesson_id is required"}), 400

    conn = _conn()
    try:
        learner = _active_learner(conn)
        lesson = conn.execute("SELECT id, title FROM lessons WHERE id = ?", (lesson_id,)).fetchone()
        if not lesson:
            return jsonify({"error": "Lesson not found"}), 404

        existing = conn.execute(
            "SELECT completed FROM lesson_progress WHERE learner_id = ? AND lesson_id = ?",
            (learner["id"], lesson_id),
        ).fetchone()
        was_completed = bool(existing and existing["completed"])
        final_completed = 1 if (completed or was_completed) else 0

        conn.execute(
            """
            INSERT INTO lesson_progress (learner_id, lesson_id, completed, last_step, updated_at)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(learner_id, lesson_id) DO UPDATE SET
                completed = MAX(lesson_progress.completed, excluded.completed),
                last_step = excluded.last_step,
                updated_at = CURRENT_TIMESTAMP
            """,
            (learner["id"], lesson_id, final_completed, last_step),
        )

        if completed and not was_completed:
            conn.execute(
                "INSERT INTO activity_log (learner_id, activity_date, points, description) VALUES (?, ?, ?, ?)",
                (learner["id"], date.today().isoformat(), 25, f"Completed: {lesson['title']}"),
            )

        conn.commit()
        return jsonify(
            {
                "status": "ok",
                "lesson_id": lesson_id,
                "completed": bool(final_completed),
                "summary": get_progress_summary(conn, learner["id"], lang=learner["language"]),
            }
        )
    finally:
        conn.close()


@api_bp.route("/progress/quiz", methods=["POST"])
@login_required
def submit_quiz():
    """Grade a lesson quiz, record attempt in SQLite, and return localized feedback."""
    data = request.get_json(silent=True) or {}
    lesson_id = data.get("lesson_id")
    answers = data.get("answers") or {}

    if not lesson_id:
        return jsonify({"error": "lesson_id is required"}), 400

    conn = _conn()
    try:
        learner = _active_learner(conn)
        lang = learner["language"]
        ui = get_ui(lang)

        row = conn.execute("SELECT id, slug, title, quiz_json FROM lessons WHERE id = ?", (lesson_id,)).fetchone()
        if not row:
            return jsonify({"error": "Lesson not found"}), 404

        parsed = parse_lesson_row(row, lang=lang)
        questions = parsed["quiz"]
        total = len(questions)
        score = 0
        results = []

        for q in questions:
            qid = q["id"]
            chosen = answers.get(qid)
            is_correct = chosen is not None and int(chosen) == int(q["correct_index"])
            if is_correct:
                score += 1
            results.append(
                {
                    "id": qid,
                    "correct": is_correct,
                    "correct_index": q["correct_index"],
                    "explanation": q["explanation"],
                }
            )

        percentage = round((score / total) * 100) if total else 0

        conn.execute(
            """
            INSERT INTO quiz_attempts (learner_id, lesson_id, score, total, percentage)
            VALUES (?, ?, ?, ?, ?)
            """,
            (learner["id"], lesson_id, score, total, percentage),
        )

        conn.execute(
            """
            INSERT INTO lesson_progress (learner_id, lesson_id, completed, last_step, updated_at)
            VALUES (?, ?, 1, 99, CURRENT_TIMESTAMP)
            ON CONFLICT(learner_id, lesson_id) DO UPDATE SET
                completed = 1,
                updated_at = CURRENT_TIMESTAMP
            """,
            (learner["id"], lesson_id),
        )

        conn.execute(
            "INSERT INTO activity_log (learner_id, activity_date, points, description) VALUES (?, ?, ?, ?)",
            (learner["id"], date.today().isoformat(), 15 + score * 5, f"Quiz: {row['title']}"),
        )
        conn.commit()

        if percentage == 100:
            encouragement = ui["quiz_encourage_perfect"]
        elif percentage >= 50:
            encouragement = ui["quiz_encourage_good"]
        else:
            encouragement = ui["quiz_encourage_try"]

        return jsonify(
            {
                "score": score,
                "total": total,
                "percentage": percentage,
                "encouragement": encouragement,
                "results": results,
                "summary": get_progress_summary(conn, learner["id"], lang=lang),
            }
        )
    finally:
        conn.close()


@api_bp.route("/assessment/submit", methods=["POST"])
@login_required
def submit_assessment():
    """Grade the 12-question Final Assessment, record attempt, and unlock certificate if eligible."""
    data = request.get_json(silent=True) or {}
    answers = data.get("answers") or {}

    conn = _conn()
    try:
        learner = _active_learner(conn)
        lang = learner["language"]
        ui = get_ui(lang)
        localized_questions = get_assessment_questions(lang)

        total = len(ASSESSMENT_STRUCTURE)
        score = 0
        breakdown = []

        for idx, meta in enumerate(ASSESSMENT_STRUCTURE):
            qid = meta["id"]
            chosen = answers.get(qid)
            is_correct = chosen is not None and int(chosen) == int(meta["correct_index"])
            if is_correct:
                score += 1
            q_text = localized_questions[idx]
            breakdown.append(
                {
                    "id": qid,
                    "category": q_text["category"],
                    "correct": is_correct,
                    "correct_index": meta["correct_index"],
                    "explanation": q_text["explanation"],
                }
            )

        percentage = round((score / total) * 100) if total else 0
        passed = 1 if percentage >= PASSING_SCORE_PCT else 0

        conn.execute(
            """
            INSERT INTO assessment_attempts (learner_id, score, total, percentage, passed, answers_json)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (learner["id"], score, total, percentage, passed, json.dumps(answers)),
        )
        conn.execute(
            "INSERT INTO activity_log (learner_id, activity_date, points, description) VALUES (?, ?, ?, ?)",
            (learner["id"], date.today().isoformat(), 30 + score * 3, f"Final Assessment: {percentage}%"),
        )
        conn.commit()

        cert, eligibility = issue_or_get_certificate(conn, learner["id"])

        message = (
            ui["assessment_passed_msg"].format(pct=percentage, score=score, total=total)
            if passed
            else ui["assessment_failed_msg"].format(pct=percentage, score=score, total=total)
        )

        download_url = (
            url_for("main.download_certificate", download_token=cert["download_token"])
            if (cert and eligibility["eligible"])
            else None
        )
        verify_url = (
            url_for("main.verify_certificate", cert_id=cert["certificate_id"])
            if (cert and eligibility["eligible"])
            else None
        )

        return jsonify(
            {
                "score": score,
                "total": total,
                "percentage": percentage,
                "passed": bool(passed),
                "message": message,
                "breakdown": breakdown,
                "eligibility": {
                    "eligible": eligibility["eligible"],
                    "all_categories_done": eligibility["all_categories_done"],
                    "all_lessons_done": eligibility["all_lessons_done"],
                    "passed_assessment": eligibility["passed_assessment"],
                    "completed_categories": eligibility["completed_categories"],
                    "total_categories": eligibility["total_categories"],
                    "completed_lessons": eligibility["completed_lessons"],
                    "total_lessons": eligibility["total_lessons"],
                },
                "certificate": (
                    {
                        "certificate_id": cert["certificate_id"],
                        "download_url": download_url,
                        "verify_url": verify_url,
                    }
                    if cert and eligibility["eligible"]
                    else None
                ),
            }
        )
    finally:
        conn.close()


@api_bp.route("/progress/summary", methods=["GET"])
@login_required
def progress_summary():
    """Return localized JSON data for Chart.js learning progress charts."""
    conn = _conn()
    try:
        learner = _active_learner(conn)
        return jsonify(get_progress_summary(conn, learner["id"], lang=learner["language"]))
    finally:
        conn.close()


@api_bp.route("/scam-check", methods=["POST"])
@login_required
def scam_check():
    """Analyze a suspicious SMS or WhatsApp text and return localized safety advice."""
    data = request.get_json(silent=True) or {}
    message = data.get("message", "")
    conn = _conn()
    try:
        learner = _active_learner(conn)
        lang = normalize_language(data.get("language") or learner["language"])
    finally:
        conn.close()
    return jsonify(analyze_scam_message(message, lang=lang))


@api_bp.route("/voice-intent", methods=["POST"])
def voice_intent():
    """Interpret spoken/typed commands in the selected voice language without unnecessary DB overhead."""
    data = request.get_json(silent=True) or {}
    transcript = data.get("transcript", "")
    explicit_lang = data.get("voice_language")
    if explicit_lang:
        voice_lang = normalize_language(explicit_lang)
    else:
        conn = _conn()
        try:
            learner = _active_learner(conn)
            voice_lang = normalize_language(learner["voice_language"])
        finally:
            conn.close()
    return jsonify(interpret_voice_command(transcript, voice_lang=voice_lang))


@api_bp.route("/tts/status", methods=["GET"])
def tts_status():
    """Report available server neural TTS languages."""
    return jsonify(
        {
            "available": is_neural_tts_available(),
            "voices": NEURAL_VOICES if is_neural_tts_available() else {},
        }
    )


@api_bp.route("/tts", methods=["POST"])
def text_to_speech():
    """Synthesize natural audio MP3 in the exact selected language with cache-friendly headers."""
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "text is required"}), 400

    explicit_lang = data.get("language")
    explicit_rate = data.get("rate")
    if explicit_lang and explicit_rate is not None:
        lang = normalize_language(explicit_lang)
        rate = explicit_rate
    else:
        conn = _conn()
        try:
            learner = _active_learner(conn)
            lang = normalize_language(explicit_lang or learner["voice_language"])
            rate = explicit_rate if explicit_rate is not None else learner["speech_rate"]
        finally:
            conn.close()

    audio_bytes = synthesize_speech(text, lang_code=lang, rate=rate)
    if not audio_bytes:
        return jsonify({"available": False, "error": "Voice synthesis unavailable"}), 503

    return Response(
        audio_bytes,
        mimetype="audio/mpeg",
        headers={"Cache-Control": "private, max-age=86400"},
    )


@api_bp.route("/lesson/<slug>/video", methods=["GET"])
@login_required
def lesson_video_by_language(slug):
    """Return language-specific video metadata, fallback mode, subtitles, and voice-over script."""
    conn = _conn()
    try:
        learner = _active_learner(conn)
        row = conn.execute("SELECT id FROM lessons WHERE slug = ?", (slug,)).fetchone()
        if not row:
            return jsonify({"error": "Lesson not found"}), 404
        req_lang = normalize_language(request.args.get("lang") or learner["language"])
        video_data = get_lesson_video(conn, row["id"], lang=req_lang, ui_lang=learner["language"])
        if not video_data:
            return jsonify({"error": "No video found for this lesson"}), 404
        return jsonify(video_data)
    finally:
        conn.close()
