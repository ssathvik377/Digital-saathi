"""Multilingual registry and translation loaders for Digital Saathi (6 languages)."""

from i18n.locales import en as ui_en, kn as ui_kn, hi as ui_hi, te as ui_te, ta as ui_ta, ml as ui_ml
from i18n.curriculum import en as cur_en, kn as cur_kn, hi as cur_hi, te as cur_te, ta as cur_ta, ml as cur_ml
from i18n.portal_ui import PORTAL_UI
from i18n.redesign_ui import REDESIGN_UI
from i18n.auth_ui import AUTH_FIRST_SCREEN_UI
from i18n.expanded_ui import EXPANDED_UI
from i18n.expanded_curriculum_part1 import EXPANDED_CURRICULUM_PART1
from i18n.expanded_curriculum_part2 import EXPANDED_CURRICULUM_PART2

DEFAULT_LANGUAGE = "en"

SUPPORTED_LANGUAGES = [
    {"code": "en", "speech_code": "en-IN", "native_name": "English", "english_name": "English"},
    {"code": "kn", "speech_code": "kn-IN", "native_name": "ಕನ್ನಡ", "english_name": "Kannada"},
    {"code": "hi", "speech_code": "hi-IN", "native_name": "हिन्दी", "english_name": "Hindi"},
    {"code": "te", "speech_code": "te-IN", "native_name": "తెలుగు", "english_name": "Telugu"},
    {"code": "ta", "speech_code": "ta-IN", "native_name": "தமிழ்", "english_name": "Tamil"},
    {"code": "ml", "speech_code": "ml-IN", "native_name": "മലയാളം", "english_name": "Malayalam"},
]

LANGUAGE_MAP = {item["code"]: item for item in SUPPORTED_LANGUAGES}

_UI_LOCALES = {
    "en": ui_en.UI,
    "kn": ui_kn.UI,
    "hi": ui_hi.UI,
    "te": ui_te.UI,
    "ta": ui_ta.UI,
    "ml": ui_ml.UI,
}

_CURRICULUM_LOCALES = {
    "en": cur_en.CURRICULUM,
    "kn": cur_kn.CURRICULUM,
    "hi": cur_hi.CURRICULUM,
    "te": cur_te.CURRICULUM,
    "ta": cur_ta.CURRICULUM,
    "ml": cur_ml.CURRICULUM,
}


def normalize_language(lang_code):
    """Return a valid supported language code, defaulting to English ('en')."""
    code = (lang_code or "").strip().lower()
    if code in LANGUAGE_MAP:
        return code
    return DEFAULT_LANGUAGE


def get_speech_code(lang_code):
    """Return the BCP-47 speech tag (e.g. 'kn-IN') for a language code."""
    return LANGUAGE_MAP[normalize_language(lang_code)]["speech_code"]


def get_ui(lang_code):
    """Return the complete UI translation dictionary for the given language."""
    lang = normalize_language(lang_code)
    merged = dict(_UI_LOCALES[lang])
    merged.update(PORTAL_UI[lang])
    merged.update(REDESIGN_UI[lang])
    merged.update(AUTH_FIRST_SCREEN_UI[lang])

    extra = EXPANDED_UI.get(lang, {})
    for key, val in extra.items():
        if key not in ("sim_extra", "voice_replies_extra"):
            merged[key] = val

    merged["sim"] = dict(merged.get("sim", {}))
    merged["sim"].update(extra.get("sim_extra", {}))

    merged["voice_replies"] = dict(merged.get("voice_replies", {}))
    merged["voice_replies"].update(extra.get("voice_replies_extra", {}))
    return merged


def get_curriculum(lang_code):
    """Return translated modules, lessons, glossary, and daily tips for all 11 courses."""
    lang = normalize_language(lang_code)
    base = _CURRICULUM_LOCALES[lang]
    extra_source = EXPANDED_CURRICULUM_PART1 if lang in EXPANDED_CURRICULUM_PART1 else EXPANDED_CURRICULUM_PART2
    extra = extra_source.get(lang, {})

    modules = dict(base.get("modules", {}))
    modules.update(extra.get("modules", {}))

    lessons = dict(base.get("lessons", {}))
    lessons.update(extra.get("lessons", {}))

    return {
        "modules": modules,
        "lessons": lessons,
        "glossary": base.get("glossary", []),
        "daily_tips": base.get("daily_tips", []),
    }
