"""Shared domain services for Digital Saathi (multilingual overlay, progress, scam checker, voice)."""

import json
import re
from datetime import date, timedelta

from i18n import LANGUAGE_MAP, get_curriculum, get_speech_code, get_ui, normalize_language


def get_learner(conn, learner_id=1):
    """Fetch the active learner profile as a dict with valid language defaults."""
    row = conn.execute("SELECT * FROM learners WHERE id = ?", (learner_id,)).fetchone()
    if not row:
        row = conn.execute("SELECT * FROM learners WHERE id = 1").fetchone()
    if not row:
        conn.execute(
            """
            INSERT INTO learners (id, name, font_scale, high_contrast, speech_rate, language, voice_language)
            VALUES (1, ?, ?, ?, ?, ?, ?)
            """,
            ("Saathi Learner", "normal", 0, 0.9, "en", "en"),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM learners WHERE id = 1").fetchone()
    learner = dict(row)
    learner["language"] = normalize_language(learner.get("language"))
    learner["voice_language"] = normalize_language(learner.get("voice_language") or learner["language"])
    return learner


def switch_or_save_learner(conn, current_learner_id, requested_name):
    """Log into an existing named profile (remembering language & progress) or save current name."""
    clean_name = (requested_name or "").strip()[:40] or "Saathi Learner"
    existing = conn.execute(
        "SELECT * FROM learners WHERE LOWER(name) = LOWER(?) LIMIT 1",
        (clean_name,),
    ).fetchone()
    if existing:
        return get_learner(conn, existing["id"])

    current = get_learner(conn, current_learner_id)
    if current["name"] == "Saathi Learner":
        conn.execute("UPDATE learners SET name = ? WHERE id = ?", (clean_name, current["id"]))
        conn.commit()
        return get_learner(conn, current["id"])

    cur = conn.execute(
        """
        INSERT INTO learners (name, font_scale, high_contrast, speech_rate, language, voice_language)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            clean_name,
            current["font_scale"],
            current["high_contrast"],
            current["speech_rate"],
            current["language"],
            current["voice_language"],
        ),
    )
    conn.commit()
    return get_learner(conn, cur.lastrowid)


def get_modules_with_progress(conn, learner_id=1, lang="en"):
    """Return all modules enriched with completion stats and localized titles/subtitles."""
    lang = normalize_language(lang)
    cur_data = get_curriculum(lang)
    mod_trans = cur_data["modules"]
    lesson_trans = cur_data["lessons"]

    modules = conn.execute("SELECT * FROM modules ORDER BY sort_order").fetchall()
    lessons = conn.execute(
        "SELECT id, module_id, slug, title, duration_minutes FROM lessons ORDER BY sort_order"
    ).fetchall()
    progress_rows = conn.execute(
        "SELECT lesson_id, completed, last_step FROM lesson_progress WHERE learner_id = ?",
        (learner_id,),
    ).fetchall()

    progress_map = {r["lesson_id"]: dict(r) for r in progress_rows}
    lessons_by_module = {}
    for lesson in lessons:
        l_dict = dict(lesson)
        lt = lesson_trans.get(lesson["slug"], {})
        l_dict["title"] = lt.get("title", l_dict["title"])
        prog = progress_map.get(lesson["id"], {"completed": 0, "last_step": 0})
        l_dict["completed"] = bool(prog["completed"])
        l_dict["last_step"] = prog["last_step"]
        lessons_by_module.setdefault(lesson["module_id"], []).append(l_dict)

    enriched = []
    for mod in modules:
        m_dict = dict(mod)
        mt = mod_trans.get(mod["slug"], {})
        m_dict["title"] = mt.get("title", m_dict["title"])
        m_dict["subtitle"] = mt.get("subtitle", m_dict["subtitle"])

        mod_lessons = lessons_by_module.get(mod["id"], [])
        total = len(mod_lessons)
        completed = sum(1 for item in mod_lessons if item["completed"])
        m_dict["lessons"] = mod_lessons
        m_dict["total_lessons"] = total
        m_dict["completed_lessons"] = completed
        m_dict["completion_pct"] = round((completed / total) * 100) if total else 0
        enriched.append(m_dict)

    return enriched


def get_next_recommended_lesson(conn, learner_id=1, lang="en"):
    """Return the first uncompleted lesson (localized), or the first lesson if all are complete."""
    lang = normalize_language(lang)
    cur_data = get_curriculum(lang)

    row = conn.execute(
        """
        SELECT l.slug, l.title, l.summary, l.duration_minutes, m.title AS module_title, m.slug AS module_slug
        FROM lessons l
        JOIN modules m ON m.id = l.module_id
        LEFT JOIN lesson_progress lp ON lp.lesson_id = l.id AND lp.learner_id = ?
        WHERE COALESCE(lp.completed, 0) = 0
        ORDER BY m.sort_order, l.sort_order
        LIMIT 1
        """,
        (learner_id,),
    ).fetchone()

    if not row:
        row = conn.execute(
            """
            SELECT l.slug, l.title, l.summary, l.duration_minutes, m.title AS module_title, m.slug AS module_slug
            FROM lessons l
            JOIN modules m ON m.id = l.module_id
            ORDER BY m.sort_order, l.sort_order
            LIMIT 1
            """
        ).fetchone()

    if not row:
        return None

    item = dict(row)
    lt = cur_data["lessons"].get(item["slug"], {})
    mt = cur_data["modules"].get(item["module_slug"], {})
    item["title"] = lt.get("title", item["title"])
    item["summary"] = lt.get("summary", item["summary"])
    item["module_title"] = mt.get("title", item["module_title"])
    return item


def get_progress_summary(conn, learner_id=1, lang="en"):
    """Build localized summary metrics and Chart.js datasets for the progress dashboard."""
    lang = normalize_language(lang)
    cur_data = get_curriculum(lang)
    modules = get_modules_with_progress(conn, learner_id, lang=lang)
    total_lessons = sum(m["total_lessons"] for m in modules)
    completed_lessons = sum(m["completed_lessons"] for m in modules)
    overall_pct = round((completed_lessons / total_lessons) * 100) if total_lessons else 0

    quiz_rows = conn.execute(
        """
        SELECT qa.score, qa.total, qa.percentage, qa.attempted_at, l.slug AS lesson_slug, l.title AS lesson_title
        FROM quiz_attempts qa
        JOIN lessons l ON l.id = qa.lesson_id
        WHERE qa.learner_id = ?
        ORDER BY qa.attempted_at DESC, qa.id DESC
        LIMIT 8
        """,
        (learner_id,),
    ).fetchall()

    avg_quiz = round(sum(r["percentage"] for r in quiz_rows) / len(quiz_rows)) if quiz_rows else 0

    today = date.today()
    days = [(today - timedelta(days=offset)).isoformat() for offset in range(6, -1, -1)]
    act_rows = conn.execute(
        """
        SELECT activity_date, SUM(points) AS total_points
        FROM activity_log
        WHERE learner_id = ? AND activity_date >= ?
        GROUP BY activity_date
        """,
        (learner_id, days[0]),
    ).fetchall()
    act_map = {r["activity_date"]: r["total_points"] for r in act_rows}

    weekly_labels = [date.fromisoformat(d).strftime("%a %d") for d in days]
    weekly_points = [int(act_map.get(d, 0)) for d in days]

    active_days = conn.execute(
        "SELECT COUNT(DISTINCT activity_date) AS cnt FROM activity_log WHERE learner_id = ?",
        (learner_id,),
    ).fetchone()["cnt"]

    recent_act_rows = conn.execute(
        """
        SELECT activity_date, points, description
        FROM activity_log
        WHERE learner_id = ?
        ORDER BY id DESC
        LIMIT 5
        """,
        (learner_id,),
    ).fetchall()

    localized_quizzes = []
    for r in reversed(quiz_rows):
        lt = cur_data["lessons"].get(r["lesson_slug"], {})
        localized_quizzes.append(
            {
                "lesson_title": lt.get("title", r["lesson_title"]),
                "score": r["score"],
                "total": r["total"],
                "percentage": r["percentage"],
                "attempted_at": str(r["attempted_at"])[:10],
            }
        )

    return {
        "total_lessons": total_lessons,
        "completed_lessons": completed_lessons,
        "overall_pct": overall_pct,
        "quizzes_taken": len(quiz_rows),
        "avg_quiz_pct": avg_quiz,
        "active_days": active_days,
        "modules": [
            {
                "title": m["title"],
                "completion_pct": m["completion_pct"],
                "completed_lessons": m["completed_lessons"],
                "total_lessons": m["total_lessons"],
            }
            for m in modules
        ],
        "recent_quizzes": localized_quizzes,
        "recent_activities": [dict(r) for r in recent_act_rows],
        "weekly_activity": {
            "labels": weekly_labels,
            "points": weekly_points,
        },
    }


def analyze_scam_message(message_text, lang="en"):
    """Evaluate a pasted or sample SMS/WhatsApp message and respond in the user's language."""
    lang = normalize_language(lang)
    verdicts = get_ui(lang)["scam_verdicts"]
    flag_texts = verdicts["flags"]

    text = (message_text or "").strip()
    if not text:
        return {
            "verdict": "empty",
            "title": verdicts["empty_title"],
            "explanation": verdicts["empty_exp"],
            "action": verdicts["empty_action"],
            "flags": [],
        }

    lower = text.lower()
    flags = []
    high_risk = False

    danger_rules = [
        (r"\b(otp|pin|cvv|password|passcode)\b|ओटीपी|पिन|ಓಟಿಪಿ|ಪಿನ್|ఓటీపీ|పిన్|ஓடிபி|பின்|ഒടിപി|പിൻ", "otp", True),
        (r"(kyc|pan\s*card|aadhaar|केवाईसी|ಕೆವೈಸಿ|కేవైసీ|கேஒய்சி|കെവൈസി).*(update|expire|block|suspend|बंद|ಬಂದ್|బ్లాక్|முடக்க|ബ്ലോക്ക്)", "kyc", False),
        (r"(electricity|power|gas|sim|bank\s*account|बिजली|ವಿದ್ಯುತ್|కరెంట్|மின்சாரம்|വൈദ്യുതി).*(disconnect|cut|block|suspend|deactivat|बंद|कट|ಕಡಿತ|కట్|துண்டிக்க|വിച്ഛേദ)", "urgency", False),
        (r"(won|winner|lottery|prize|jackpot|lakh|crore|free\s*gift|लॉटरी|लाटरी|ಲಾಟರಿ|లాటరీ|லாட்டரி|ലോട്ടറി)", "lottery", False),
        (r"(anydesk|teamviewer|quicksupport|screen\s*shar)", "screen", True),
        (r"(http://|https://|bit\.ly|tinyurl|\.xyz|\.top)", "link", False),
        (r"(refund|cashback|रीफंड|ರೀಫಂಡ್|రీఫండ్|ரீஃபண்ட்|റീഫണ്ട്).*(enter\s*pin|upi\s*pin|accept|डालें|ಒತ್ತಿ|కొట్టండి|உள்ளிடு|നൽക)", "refund", True),
    ]

    for pattern, key, is_critical in danger_rules:
        if re.search(pattern, lower):
            flags.append(flag_texts[key])
            if is_critical:
                high_risk = True

    if len(flags) >= 2 or high_risk:
        return {
            "verdict": "danger",
            "title": verdicts["danger_title"],
            "explanation": verdicts["danger_exp"],
            "action": verdicts["danger_action"],
            "flags": flags,
        }

    if len(flags) == 1:
        return {
            "verdict": "caution",
            "title": verdicts["caution_title"],
            "explanation": verdicts["caution_exp"],
            "action": verdicts["caution_action"],
            "flags": flags,
        }

    return {
        "verdict": "safe",
        "title": verdicts["safe_title"],
        "explanation": verdicts["safe_exp"],
        "action": verdicts["safe_action"],
        "flags": [verdicts["safe_flag"]],
    }


def interpret_voice_command(transcript, voice_lang="en"):
    """Map spoken or typed natural language in all 6 languages to actions & localized answers."""
    voice_lang = normalize_language(voice_lang)
    replies = get_ui(voice_lang)["voice_replies"]
    speech_code = get_speech_code(voice_lang)
    text = (transcript or "").lower().strip()

    def _resp(intent, reply_key, action=None):
        return {
            "intent": intent,
            "reply": replies[reply_key],
            "action": action,
            "voice_language": voice_lang,
            "speech_code": speech_code,
        }

    if not text:
        return _resp("unknown", "unknown")

    if any(k in text for k in [
        "bigger", "larger", "large text", "zoom", "increase text", "font",
        "ದೊಡ್ಡ", "अक्षर बड़े", "बड़ा", "పెద్దవి", "పెద్ద", "பெரிதாக்கு", "பெரிய", "വലുതാക്ക", "വലുത്",
    ]):
        return _resp("font_increase", "font_increase", {"type": "font_scale", "value": "xlarge"})

    if any(k in text for k in ["normal text", "smaller", "reset text", "ಸಾಮಾನ್ಯ", "सामान्य", "సాధారణ", "சாதாரண", "സാധാരണ"]):
        return _resp("font_normal", "font_normal", {"type": "font_scale", "value": "normal"})

    if any(k in text for k in ["contrast", "ಕಾಂಟ್ರಾಸ್ಟ್", "कॉन्ट्रास्ट", "కాంట్రాస్ట్", "மாறுபாடு", "കോൺട്രാസ്റ്റ്"]):
        return _resp("toggle_contrast", "toggle_contrast", {"type": "toggle_contrast"})

    if any(k in text for k in ["read", "aloud", "ಓದಿ", "सुनें", "पढ़", "చదవ", "విన", "வாசி", "വായിക്ക", "കേൾക്ക"]):
        return _resp("read_page", "read_page", {"type": "read_page"})

    if any(k in text for k in ["wi-fi", "wifi", "ವೈ-ಫೈ", "ವೈಫೈ", "वाई-फाई", "वाईफाई", "వై-ఫై", "వైఫై", "வை-ஃபை", "வைஃபை", "വൈ-ഫൈ", "വൈഫൈ"]):
        return _resp("explain_wifi", "explain_wifi")

    if any(k in text for k in ["otp", "ओटीपी", "ಓಟಿಪಿ", "ఓటీపీ", "ஓடிபி", "ഒടിപി"]):
        return _resp("explain_otp", "explain_otp")

    if any(k in text for k in ["how to use upi", "upi safe", "ಯುಪಿಐ ಸುರಕ್ಷಿತ", "यूपीआई सुरक्षित", "యూపీఐ సురక్షిత", "upi பாதுகாப்", "upi സുരക്ഷിത"]):
        return _resp("explain_upi", "explain_upi")

    if any(k in text for k in ["explain whatsapp", "ವಾಟ್ಸಾಪ್ ಕರೆ", "व्हाट्सऐप कॉल", "వాట్సాప్ కాల్స్", "வாட்ஸ்அப் அழைப்பு", "വാട്ട്‌സ്ആപ്പ് കോൾ"]):
        return _resp("explain_whatsapp", "explain_whatsapp")

    if any(k in text for k in ["touch", "volume", "button", "ಟಚ್", "ध्वनि", "वॉल्यूम", "టచ్", "தொடு", "ടച്ച്"]):
        return _resp("explain_phone", "explain_phone")

    if any(k in text for k in ["health", "doctor", "hospital", "clinic", "medicine", "ಆರೋಗ್ಯ", "ವೈದ್ಯ", "स्वास्थ्य", "डॉक्टर", "ఆరోగ్యం", "డాక్టర్", "நலம்", "மருத்துவர்", "ആരോഗ്യം", "ഡോക്ടർ"]):
        return _resp("navigate", "nav_health", {"type": "navigate", "url": "/module/digital-health-services"})

    if any(k in text for k in ["shop", "shopping", "order", "delivery", "parcel", "cod", "ಶಾಪಿಂಗ್", "ಆರ್ಡರ್", "शॉपिंग", "डिलीवरी", "షాపింగ్", "డెలివరీ", "ஷாப்பிங்", "டெலிவரி", "ഷോപ്പിംഗ്", "ഡെലിവറി"]):
        return _resp("navigate", "nav_shopping", {"type": "navigate", "url": "/module/online-shopping-delivery"})

    if any(k in text for k in ["map", "maps", "direction", "navigation", "pharmacy", "location", "ಮ್ಯಾಪ್", "ದಾರಿ", "मैप्स", "रास्ता", "మ్యాప్స్", "దారి", "மேப்ஸ்", "வழி", "മാപ്സ്", "വഴി"]):
        return _resp("navigate", "nav_maps", {"type": "navigate", "url": "/module/maps-navigation"})

    if any(k in text for k in ["cloud", "backup", "document", "digilocker", "photo", "pdf", "ಕ್ಲೌಡ್", "ಬ್ಯಾಕಪ್", "ದಾಖಲೆ", "क्लाउड", "बैकअप", "दस्तावेज़", "క్లౌడ్", "బ్యాకప్", "கிளவுட்", "ஆவணங்கள்", "ക്ലൗഡ്", "രേഖകൾ"]):
        return _resp("navigate", "nav_cloud", {"type": "navigate", "url": "/module/digital-documents-cloud"})

    if any(k in text for k in ["youtube", "music", "entertainment", "audiobook", "news", "bhajan", "ಯೂಟ್ಯೂಬ್", "ಸಂಗೀತ", "यूट्यूब", "संगीत", "ऑडियोबुक", "యూట్యూబ్", "సంగీతం", "யூடியூப்", "இசை", "യൂട്യൂബ്", "സംഗീതം"]):
        return _resp("navigate", "nav_entertainment", {"type": "navigate", "url": "/module/digital-learning-entertainment"})

    if any(k in text for k in ["whatsapp", "video call", "ವಾಟ್ಸಾಪ್", "व्हाट्सऐप", "వాట్సాప్", "வாட்ஸ்அப்", "വാട്ട്‌സ്ആപ്പ്"]):
        return _resp("navigate", "nav_whatsapp", {"type": "navigate", "url": "/module/whatsapp-calling"})

    if any(k in text for k in ["upi", "payment", "pay", "यूपीआई", "भुगतान", "ಯುಪಿಐ", "ಪಾವತಿ", "యూపీఐ", "చెల్లింపు", "கட்டணம்", "പേയ്‌മെന്റ്"]):
        return _resp("navigate", "nav_upi", {"type": "navigate", "url": "/module/upi-payments"})

    if any(k in text for k in ["scam", "fraud", "safety", "practice", "ಮೋಸ", "ಅಭ್ಯಾಸ", "स्कैम", "अभ्यास", "धोखा", "మోసం", "సాధన", "மோசடி", "பயிற்சி", "തട്ടിപ്പ്", "പരിശീലന"]):
        return _resp("navigate", "nav_practice", {"type": "navigate", "url": "/practice"})

    if any(k in text for k in ["progress", "chart", "score", "certificate", "ಪ್ರಗತಿ", "प्रगति", "పురోగతి", "முன்னேற்றம்", "പുരോഗതി"]):
        return _resp("navigate", "nav_progress", {"type": "navigate", "url": "/progress"})

    if any(k in text for k in ["glossary", "word", "meaning", "dictionary", "ಪದ", "शब्द", "పద", "சொற்", "വാക്ക്", "ടെക്"]):
        return _resp("navigate", "nav_glossary", {"type": "navigate", "url": "/glossary"})

    if any(k in text for k in ["lesson", "module", "ಪಾಠ", "पाठ", "పాఠ", "பாடம்", "പാഠ"]):
        return _resp("navigate", "nav_lessons", {"type": "navigate", "url": "/lessons"})

    if any(k in text for k in ["home", "ಮುಖಪುಟ", "मुख्य पृष्ठ", "హోమ్", "முகப்பு", "ഹോം"]):
        return _resp("navigate", "nav_home", {"type": "navigate", "url": "/"})

    if any(k in text for k in ["help", "ಸಹಾಯ", "मदद", "సహాయం", "உதவி", "സഹായം"]):
        return _resp("help", "help")

    return _resp("unknown", "unknown")


def get_daily_tip(lang="en"):
    """Return a consistent daily safety tip in the selected language."""
    tips = get_curriculum(lang)["daily_tips"]
    day_index = date.today().timetuple().tm_yday % len(tips)
    return tips[day_index]


def parse_lesson_row(row, lang="en"):
    """Convert a SQLite lesson Row into a localized dict with steps and quiz arrays."""
    lang = normalize_language(lang)
    cur_data = get_curriculum(lang)
    lt = cur_data["lessons"].get(row["slug"], {})
    mt = cur_data["modules"].get(row["module_slug"], {}) if "module_slug" in row.keys() else {}

    data = dict(row)
    data["title"] = lt.get("title", data.get("title", ""))
    data["summary"] = lt.get("summary", data.get("summary", ""))
    if "module_title" in data:
        data["module_title"] = mt.get("title", data["module_title"])

    base_steps = json.loads(data["steps_json"]) if "steps_json" in data else []
    trans_steps = lt.get("steps", [])
    merged_steps = []
    for idx, step in enumerate(base_steps):
        s_copy = dict(step)
        if idx < len(trans_steps):
            s_copy.update(trans_steps[idx])
        merged_steps.append(s_copy)
    data["steps"] = merged_steps

    base_quiz = json.loads(data["quiz_json"])
    trans_quiz = lt.get("quiz", [])
    merged_quiz = []
    for idx, q in enumerate(base_quiz):
        q_copy = dict(q)
        if idx < len(trans_quiz):
            q_copy.update(trans_quiz[idx])
        merged_quiz.append(q_copy)
    data["quiz"] = merged_quiz

    return data


def get_localized_glossary(conn, lang="en"):
    """Return glossary terms translated into the requested language."""
    lang = normalize_language(lang)
    cur_glossary = get_curriculum(lang)["glossary"]
    trans_map = {item["key"]: item for item in cur_glossary}
    rows = conn.execute("SELECT * FROM glossary ORDER BY id").fetchall()
    result = []
    for r in rows:
        item = dict(r)
        tr = trans_map.get(item["term"])
        if tr:
            item["term"] = tr["term"]
            item["simple_meaning"] = tr["simple_meaning"]
            item["real_life_example"] = tr["real_life_example"]
        result.append(item)
    return result


def get_lesson_video(conn, lesson_id, lang="en", ui_lang=None):
    """Fetch language-matched video, check course alternative/subtitles, and provide translated voice-over script."""
    target_lang = normalize_language(lang)
    display_lang = normalize_language(ui_lang or target_lang)
    target_ui = get_ui(target_lang)
    display_ui = get_ui(display_lang)
    target_native_name = LANGUAGE_MAP[target_lang]["native_name"]

    lesson_row = conn.execute(
        """
        SELECT l.*, m.slug AS module_slug, m.title AS module_title
        FROM lessons l
        JOIN modules m ON m.id = l.module_id
        WHERE l.id = ?
        """,
        (lesson_id,),
    ).fetchone()

    # 1. Exact lesson + selected language
    row = conn.execute(
        "SELECT * FROM lesson_videos WHERE lesson_id = ? AND language_code = ?",
        (lesson_id, target_lang),
    ).fetchone()
    fallback_mode = "native"
    is_fallback = False

    # 2. If unavailable in selected language, search for an alternative video in the same course
    if not row and lesson_row and target_lang != "en":
        row = conn.execute(
            """
            SELECT lv.*
            FROM lesson_videos lv
            JOIN lessons l ON l.id = lv.lesson_id
            WHERE l.module_id = ? AND lv.language_code = ?
            ORDER BY l.sort_order, lv.id
            LIMIT 1
            """,
            (lesson_row["module_id"], target_lang),
        ).fetchone()
        if row:
            fallback_mode = "course_alternative"
            is_fallback = True

    # 3. Otherwise check English / default lesson video and inspect subtitle availability
    if not row and target_lang != "en":
        row = conn.execute(
            "SELECT * FROM lesson_videos WHERE lesson_id = ? AND language_code = 'en'",
            (lesson_id,),
        ).fetchone()
        if row:
            is_fallback = True
            fallback_mode = "subtitled" if row["has_subtitles"] else "assisted"

    if not row:
        row = conn.execute(
            "SELECT * FROM lesson_videos WHERE lesson_id = ? ORDER BY id LIMIT 1",
            (lesson_id,),
        ).fetchone()
        if row:
            is_fallback = row["language_code"] != target_lang
            if is_fallback:
                fallback_mode = "subtitled" if row["has_subtitles"] else "assisted"

    if not row:
        return None

    # Build translated subtitles & voice-over narration in target_lang
    subtitle_lines = []
    voiceover_script = ""
    if lesson_row:
        loc = parse_lesson_row(lesson_row, lang=target_lang)
        subtitle_lines = [{"title": s["title"], "text": s["body"]} for s in loc.get("steps", [])]
        voiceover_parts = [loc.get("title", ""), loc.get("summary", "")]
        voiceover_parts.extend(f"{s['title']}. {s['body']}" for s in loc.get("steps", []))
        voiceover_script = " ".join(p.strip() for p in voiceover_parts if p and p.strip())

    voiceover_label = display_ui["video_voiceover_btn"].format(lang_name=target_native_name)
    if fallback_mode == "native":
        status_message = display_ui["video_native_msg"].format(lang_name=target_native_name)
    elif fallback_mode == "course_alternative":
        status_message = display_ui["video_fallback_course_alt"].format(lang_name=target_native_name)
    elif fallback_mode == "subtitled":
        status_message = display_ui["video_subtitles_fallback"]
    else:
        status_message = display_ui["video_fallback_no_cc"].format(
            lang_name=target_native_name,
            voiceover=voiceover_label,
        )

    yt_id = row["youtube_id"]
    cc_lang = target_lang if is_fallback else row["language_code"]
    source_lang_name = LANGUAGE_MAP[normalize_language(row["language_code"])]["native_name"]

    return {
        "id": row["id"],
        "lesson_id": row["lesson_id"],
        "language_code": row["language_code"],
        "source_language_name": source_lang_name,
        "selected_language": target_lang,
        "selected_language_name": target_native_name,
        "youtube_id": yt_id,
        "title": row["title"],
        "channel_name": row["channel_name"],
        "has_subtitles": bool(row["has_subtitles"]),
        "is_fallback": is_fallback,
        "fallback_mode": fallback_mode,
        "status_message": status_message,
        "voiceover_label": display_ui["video_voiceover_btn"].format(lang_name=target_native_name),
        "subtitles_heading": display_ui["video_subtitles_guide_title"].format(lang_name=target_native_name),
        "subtitle_lines": subtitle_lines,
        "voiceover_script": voiceover_script,
        "thumbnail_url": f"https://i.ytimg.com/vi/{yt_id}/hqdefault.jpg",
        "watch_url": f"https://www.youtube.com/watch?v={yt_id}",
        "embed_url": (
            f"https://www.youtube.com/embed/{yt_id}"
            f"?enablejsapi=1&rel=0&modestbranding=1&cc_load_policy=1&cc_lang_pref={cc_lang}&hl={target_lang}&autoplay=0"
        ),
    }
