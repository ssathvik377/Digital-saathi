"""Neural Text-to-Speech synthesis service with fast LRU + disk caching for all 6 languages."""

import asyncio
from collections import OrderedDict
import hashlib
import os
import threading

try:
    import edge_tts
except ImportError:  # pragma: no cover
    edge_tts = None

NEURAL_VOICES = {
    "en": "en-IN-NeerjaNeural",
    "kn": "kn-IN-SapnaNeural",
    "hi": "hi-IN-SwaraNeural",
    "te": "te-IN-ShrutiNeural",
    "ta": "ta-IN-PallaviNeural",
    "ml": "ml-IN-SobhanaNeural",
}

_AUDIO_CACHE = OrderedDict()
_MAX_CACHE_ITEMS = 256
_CACHE_LOCK = threading.Lock()
_THREAD_LOCAL = threading.local()

_CACHE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "instance", "tts_cache")


def is_neural_tts_available():
    """Return True if edge-tts is installed."""
    return edge_tts is not None


def _rate_to_edge_str(rate):
    """Convert float rate (e.g. 0.85 -> '-15%') into edge-tts rate syntax."""
    try:
        val = float(rate)
    except (TypeError, ValueError):
        val = 0.9
    val = max(0.65, min(1.2, val))
    pct = round((val - 1.0) * 100)
    return f"{pct:+d}%"


async def _synthesize_async(text, voice_name, rate_str):
    communicate = edge_tts.Communicate(text=text, voice=voice_name, rate=rate_str)
    chunks = []
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            chunks.append(chunk["data"])
    return b"".join(chunks)


def _get_thread_loop():
    loop = getattr(_THREAD_LOCAL, "loop", None)
    if loop is None or loop.is_closed():
        loop = asyncio.new_event_loop()
        _THREAD_LOCAL.loop = loop
    return loop


def _synthesize_speech_bytes(clean_text, voice_name, rate_str):
    """Run edge-tts synthesis synchronously on a reusable thread-local asyncio loop."""
    loop = _get_thread_loop()
    return loop.run_until_complete(_synthesize_async(clean_text, voice_name, rate_str))


def _put_memory_cache(cache_key, audio_bytes):
    with _CACHE_LOCK:
        _AUDIO_CACHE[cache_key] = audio_bytes
        _AUDIO_CACHE.move_to_end(cache_key)
        if len(_AUDIO_CACHE) > _MAX_CACHE_ITEMS:
            _AUDIO_CACHE.popitem(last=False)


def _read_disk_cache(cache_key):
    path = os.path.join(_CACHE_DIR, f"{cache_key}.mp3")
    if os.path.isfile(path):
        try:
            with open(path, "rb") as fh:
                return fh.read()
        except OSError:
            return None
    return None


def _write_disk_cache(cache_key, audio_bytes):
    try:
        os.makedirs(_CACHE_DIR, exist_ok=True)
        tmp_path = os.path.join(_CACHE_DIR, f"{cache_key}.tmp")
        final_path = os.path.join(_CACHE_DIR, f"{cache_key}.mp3")
        with open(tmp_path, "wb") as fh:
            fh.write(audio_bytes)
        os.replace(tmp_path, final_path)
    except OSError:
        pass


def synthesize_speech(text, lang_code="en", rate=0.9):
    """Synthesize MP3 bytes for the given language and text with memory + disk cache."""
    if edge_tts is None:
        return None

    clean_text = " ".join((text or "").strip().split())[:2400]
    if not clean_text:
        return None

    voice_name = NEURAL_VOICES.get(lang_code)
    if not voice_name:
        return None

    rate_str = _rate_to_edge_str(rate)
    cache_key = hashlib.sha256(f"{lang_code}|{voice_name}|{rate_str}|{clean_text}".encode("utf-8")).hexdigest()

    # 1. Fast L1 in-memory LRU cache
    with _CACHE_LOCK:
        cached = _AUDIO_CACHE.get(cache_key)
        if cached is not None:
            _AUDIO_CACHE.move_to_end(cache_key)
            return cached

    # 2. Persistent L2 disk cache
    disk_bytes = _read_disk_cache(cache_key)
    if disk_bytes:
        _put_memory_cache(cache_key, disk_bytes)
        return disk_bytes

    # 3. Synthesize cleanly via reusable thread-local asyncio loop
    try:
        audio_bytes = _synthesize_speech_bytes(clean_text, voice_name, rate_str)
    except Exception:
        return None

    if not audio_bytes:
        return None

    _put_memory_cache(cache_key, audio_bytes)
    _write_disk_cache(cache_key, audio_bytes)
    return audio_bytes
