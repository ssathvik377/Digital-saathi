/**
 * Digital Saathi - Multilingual Accessibility, Web Speech TTS/Recognition & Neural Audio Fallback
 */
(function () {
    "use strict";

    const body = document.body;
    const ui = JSON.parse(document.getElementById("saathi-ui-json").textContent);
    const languages = JSON.parse(document.getElementById("saathi-languages-json").textContent);
    const langByCode = Object.fromEntries(languages.map((l) => [l.code, l]));

    let currentSpeechRate = parseFloat(body.dataset.speechRate || "0.9");
    let currentUiLang = body.dataset.uiLang || "en";
    let currentVoiceLang = body.dataset.voiceLang || currentUiLang;

    let lastSpokenText = "";
    let lastSpokenLang = "";
    let playbackState = "idle"; // 'idle' | 'loading' | 'speaking' | 'paused'
    let activeEngine = null; // 'browser' | 'neural' | null
    let playbackSessionId = 0;

    let availableVoices = [];
    let voicesLoaded = false;
    let voicesInitPromise = null;
    const voiceCacheByLang = {};
    let neuralTtsAvailable = null; // null = unknown, true/false after /api/tts/status

    // Client-side LRU audio ObjectURL cache so repeats & frequent phrases are instant (0ms)
    const neuralAudioUrlCache = new Map();
    const MAX_CLIENT_AUDIO_CACHE = 50;

    // Neural HTML5 Audio element state
    let currentAudio = null;

    function getSpeechCode(langCode) {
        return (langByCode[langCode] && langByCode[langCode].speech_code) || "en-IN";
    }

    function getLangNativeName(langCode) {
        return (langByCode[langCode] && langByCode[langCode].native_name) || langCode;
    }

    function getLangEnglishName(langCode) {
        return (langByCode[langCode] && langByCode[langCode].english_name) || langCode;
    }

    window.saathiGetCsrfToken = function () {
        const meta = document.querySelector('meta[name="csrf-token"]');
        return meta ? meta.getAttribute("content") : "";
    };

    function postHeaders() {
        return {
            "Content-Type": "application/json",
            "X-CSRFToken": window.saathiGetCsrfToken(),
        };
    }

    function saveProfilePreferences(payload) {
        return fetch("/api/profile", {
            method: "POST",
            headers: postHeaders(),
            body: JSON.stringify(payload),
        }).then((r) => r.json());
    }

    // --- Fast Cached Browser Voice Discovery ---
    function clearVoiceSelectionCache() {
        Object.keys(voiceCacheByLang).forEach((k) => delete voiceCacheByLang[k]);
    }

    function refreshVoices() {
        if (!("speechSynthesis" in window)) return [];
        const list = window.speechSynthesis.getVoices() || [];
        if (list.length > 0) {
            availableVoices = list;
            voicesLoaded = true;
        }
        return availableVoices;
    }

    function ensureVoicesLoaded(timeoutMs = 250) {
        if (voicesLoaded || !("speechSynthesis" in window)) {
            return Promise.resolve(availableVoices);
        }
        const current = refreshVoices();
        if (current.length > 0) {
            return Promise.resolve(current);
        }
        if (voicesInitPromise) {
            return voicesInitPromise;
        }
        voicesInitPromise = new Promise((resolve) => {
            let done = false;
            const finish = () => {
                if (done) return;
                done = true;
                voicesLoaded = true;
                resolve(refreshVoices());
            };
            setTimeout(finish, timeoutMs);
        });
        return voicesInitPromise;
    }

    function findVoiceForLanguage(langCode) {
        if (Object.prototype.hasOwnProperty.call(voiceCacheByLang, langCode)) {
            return voiceCacheByLang[langCode];
        }
        const list = refreshVoices();
        if (!list.length) return null;

        const target = getSpeechCode(langCode).toLowerCase(); // e.g. kn-in
        const base = target.split("-")[0]; // e.g. kn
        const engName = getLangEnglishName(langCode).toLowerCase();
        const natName = getLangNativeName(langCode).toLowerCase();

        const matches = list.filter((v) => {
            const vLang = (v.lang || "").replace("_", "-").toLowerCase();
            const vName = (v.name || "").toLowerCase();
            return (
                vLang === target ||
                vLang.startsWith(base + "-") ||
                vLang === base ||
                vName.includes(engName) ||
                (natName && vName.includes(natName))
            );
        });

        if (!matches.length) {
            voiceCacheByLang[langCode] = null;
            return null;
        }

        // Score voices: exact BCP-47 match + Online/Natural/Google preferred
        matches.sort((a, b) => {
            const score = (v) => {
                const vLang = (v.lang || "").replace("_", "-").toLowerCase();
                const vName = (v.name || "").toLowerCase();
                let s = 0;
                if (vLang === target) s += 10;
                else if (vLang.startsWith(base + "-")) s += 5;
                if (vName.includes("natural") || vName.includes("online") || vName.includes("google")) s += 3;
                return s;
            };
            return score(b) - score(a);
        });

        voiceCacheByLang[langCode] = matches[0];
        return matches[0];
    }

    function checkNeuralTtsStatus() {
        if (neuralTtsAvailable !== null) {
            return Promise.resolve(neuralTtsAvailable);
        }
        return fetch("/api/tts/status")
            .then((r) => r.json())
            .then((data) => {
                neuralTtsAvailable = Boolean(data && data.available);
                return neuralTtsAvailable;
            })
            .catch(() => {
                neuralTtsAvailable = false;
                return false;
            });
    }

    function formatUnavailableMessage(langCode) {
        const speechCode = getSpeechCode(langCode);
        const langName = getLangNativeName(langCode);
        return (ui.voice_unavailable_notice || "Voice for {lang_name} ({speech_code}) is not available.")
            .replace("{lang_name}", langName)
            .replace("{speech_code}", speechCode);
    }

    function showVoiceUnavailableNotice(langCode, targetEl) {
        const msg = formatUnavailableMessage(langCode);
        if (targetEl) {
            targetEl.textContent = msg;
            targetEl.classList.remove("d-none");
        }
        const globalNotice = document.getElementById("global-voice-notice");
        if (globalNotice) {
            globalNotice.textContent = msg;
            globalNotice.classList.remove("d-none");
        }
    }

    function hideVoiceUnavailableNotices() {
        ["voice-unavailable-alert", "page-voice-unavailable", "global-voice-notice"].forEach((id) => {
            const el = document.getElementById(id);
            if (el) el.classList.add("d-none");
        });
    }

    function updateVoiceAvailabilityBanner() {
        const alertEls = [
            document.getElementById("voice-unavailable-alert"),
            document.getElementById("page-voice-unavailable"),
        ].filter(Boolean);
        Promise.all([ensureVoicesLoaded(), checkNeuralTtsStatus()]).then(([, hasNeural]) => {
            const browserVoice = findVoiceForLanguage(currentVoiceLang);
            alertEls.forEach((el) => {
                if (!browserVoice && !hasNeural) {
                    el.textContent = formatUnavailableMessage(currentVoiceLang);
                    el.classList.remove("d-none");
                } else {
                    el.classList.add("d-none");
                }
            });
        });
    }

    if ("speechSynthesis" in window) {
        refreshVoices();
        window.speechSynthesis.onvoiceschanged = () => {
            clearVoiceSelectionCache();
            refreshVoices();
            voicesLoaded = availableVoices.length > 0;
            updateVoiceAvailabilityBanner();
        };
    }
    checkNeuralTtsStatus();

    // --- Unified Playback Controls (Idle, Loading, Speaking, Paused) ---
    function updatePlaybackButtons(state) {
        playbackState = state; // 'idle' | 'loading' | 'speaking' | 'paused'
        document.querySelectorAll(".saathi-ctrl-loading").forEach((el) => el.classList.toggle("d-none", state !== "loading"));
        document.querySelectorAll(".saathi-ctrl-play").forEach((el) => el.classList.toggle("d-none", state !== "idle"));
        document.querySelectorAll(".saathi-ctrl-pause").forEach((el) => el.classList.toggle("d-none", state !== "speaking"));
        document.querySelectorAll(".saathi-ctrl-resume").forEach((el) => el.classList.toggle("d-none", state !== "paused"));
        document.querySelectorAll(".saathi-ctrl-stop").forEach((el) => el.classList.toggle("d-none", state === "idle"));
        document.querySelectorAll(".saathi-ctrl-repeat").forEach((el) => el.classList.toggle("d-none", !lastSpokenText || state === "loading"));
    }

    function setVoiceUiStatus(statusMessage) {
        const panelStatus = document.getElementById("voice-status-text");
        const pageStatus = document.getElementById("page-voice-status");
        if (panelStatus && statusMessage) panelStatus.textContent = statusMessage;
        if (pageStatus && statusMessage) pageStatus.textContent = statusMessage;
    }

    function cleanupAudioElement() {
        if (currentAudio) {
            currentAudio.pause();
            currentAudio.onended = null;
            currentAudio.onerror = null;
            currentAudio = null;
        }
    }

    function cacheAudioUrl(key, url) {
        if (neuralAudioUrlCache.has(key)) {
            neuralAudioUrlCache.delete(key);
        }
        neuralAudioUrlCache.set(key, url);
        if (neuralAudioUrlCache.size > MAX_CLIENT_AUDIO_CACHE) {
            const oldestKey = neuralAudioUrlCache.keys().next().value;
            const oldestUrl = neuralAudioUrlCache.get(oldestKey);
            neuralAudioUrlCache.delete(oldestKey);
            if (oldestUrl) URL.revokeObjectURL(oldestUrl);
        }
    }

    window.saathiStopSpeaking = function () {
        playbackSessionId += 1;
        if ("speechSynthesis" in window) {
            window.speechSynthesis.cancel();
        }
        cleanupAudioElement();
        activeEngine = null;
        updatePlaybackButtons("idle");
    };

    window.saathiPauseSpeaking = function () {
        if (playbackState !== "speaking") return;
        if (activeEngine === "browser" && "speechSynthesis" in window) {
            window.speechSynthesis.pause();
            updatePlaybackButtons("paused");
        } else if (activeEngine === "neural" && currentAudio) {
            currentAudio.pause();
            updatePlaybackButtons("paused");
        }
    };

    window.saathiResumeSpeaking = function () {
        if (playbackState !== "paused") return;
        if (activeEngine === "browser" && "speechSynthesis" in window) {
            window.speechSynthesis.resume();
            updatePlaybackButtons("speaking");
        } else if (activeEngine === "neural" && currentAudio) {
            currentAudio.play().then(() => updatePlaybackButtons("speaking")).catch(() => updatePlaybackButtons("idle"));
        }
    };

    function splitIntoSpeechChunks(text, firstChunkLimit = 280, nextChunkLimit = 320) {
        const clean = (text || "").replace(/\s+/g, " ").trim();
        if (!clean) return [];
        const rawSentences = clean.split(/(?<=[.!?।॥])\s+/);
        const chunks = [];
        let buffer = "";

        for (const part of rawSentences) {
            const maxLen = chunks.length === 0 ? firstChunkLimit : nextChunkLimit;
            if ((buffer + " " + part).trim().length <= maxLen) {
                buffer = (buffer + " " + part).trim();
            } else {
                if (buffer) chunks.push(buffer);
                if (part.length <= maxLen) {
                    buffer = part;
                } else {
                    const words = part.split(" ");
                    let sub = "";
                    for (const w of words) {
                        const curMax = chunks.length === 0 ? firstChunkLimit : nextChunkLimit;
                        if ((sub + " " + w).trim().length <= curMax) {
                            sub = (sub + " " + w).trim();
                        } else {
                            if (sub) chunks.push(sub);
                            sub = w;
                        }
                    }
                    buffer = sub;
                }
            }
        }
        if (buffer) chunks.push(buffer);
        return chunks;
    }

    function speakWithBrowserVoice(text, matchedVoice, targetLang, sessionId, onEndCallback) {
        activeEngine = "browser";
        const chunks = splitIntoSpeechChunks(text, 280, 320);
        if (!chunks.length) {
            updatePlaybackButtons("idle");
            return;
        }

        window.speechSynthesis.cancel();
        updatePlaybackButtons("speaking");
        setVoiceUiStatus(ui.voice_speaking_now || "Speaking now...");

        // Queue all chunks directly onto Web Speech API to eliminate inter-sentence timer gaps
        chunks.forEach((chunkText, idx) => {
            const utterance = new SpeechSynthesisUtterance(chunkText);
            utterance.voice = matchedVoice;
            utterance.lang = matchedVoice.lang || getSpeechCode(targetLang);
            utterance.rate = currentSpeechRate;
            utterance.pitch = 1.0;

            const isLast = idx === chunks.length - 1;
            if (isLast) {
                utterance.onend = () => {
                    if (sessionId !== playbackSessionId) return;
                    activeEngine = null;
                    updatePlaybackButtons("idle");
                    if (typeof onEndCallback === "function") onEndCallback();
                };
            }
            utterance.onerror = () => {
                if (sessionId !== playbackSessionId) return;
                activeEngine = null;
                updatePlaybackButtons("idle");
            };

            window.speechSynthesis.speak(utterance);
        });
    }

    function fetchNeuralAudioUrl(chunkText, targetLang, rate) {
        const cacheKey = `${targetLang}|${rate}|${chunkText}`;
        if (neuralAudioUrlCache.has(cacheKey)) {
            return Promise.resolve(neuralAudioUrlCache.get(cacheKey));
        }
        return fetch("/api/tts", {
            method: "POST",
            headers: postHeaders(),
            body: JSON.stringify({
                text: chunkText,
                language: targetLang,
                rate: rate,
            }),
        })
            .then((res) => {
                if (!res.ok) throw new Error("TTS unavailable");
                return res.blob();
            })
            .then((blob) => {
                const url = URL.createObjectURL(blob);
                cacheAudioUrl(cacheKey, url);
                return url;
            });
    }

    function speakWithNeuralFallback(text, targetLang, sessionId, onEndCallback) {
        activeEngine = "neural";
        // Split long texts so the 1st sentence starts playing immediately while later chunks prefetch in parallel
        const chunks = text.length > 260 ? splitIntoSpeechChunks(text, 200, 620) : [text];
        const rateSnapshot = currentSpeechRate;

        updatePlaybackButtons("loading");
        setVoiceUiStatus(ui.voice_preparing || "Preparing voice...");

        // Start fetching all chunks immediately (chunk 0 starts playing right away; chunk 1+ warms in parallel)
        const pendingUrls = chunks.map((chunk) => fetchNeuralAudioUrl(chunk, targetLang, rateSnapshot));

        const playChunkAt = (idx) => {
            if (sessionId !== playbackSessionId) return Promise.resolve(false);
            if (idx >= pendingUrls.length) {
                cleanupAudioElement();
                activeEngine = null;
                updatePlaybackButtons("idle");
                if (typeof onEndCallback === "function") onEndCallback();
                return Promise.resolve(true);
            }

            return pendingUrls[idx]
                .then((audioUrl) => {
                    if (sessionId !== playbackSessionId) return false;
                    cleanupAudioElement();
                    currentAudio = new Audio(audioUrl);
                    currentAudio.onended = () => {
                        if (sessionId !== playbackSessionId) return;
                        playChunkAt(idx + 1);
                    };
                    currentAudio.onerror = () => {
                        if (sessionId !== playbackSessionId) return;
                        cleanupAudioElement();
                        activeEngine = null;
                        updatePlaybackButtons("idle");
                        showVoiceUnavailableNotice(targetLang, document.getElementById("voice-unavailable-alert"));
                    };
                    return currentAudio.play().then(() => {
                        if (sessionId !== playbackSessionId) return false;
                        hideVoiceUnavailableNotices();
                        updatePlaybackButtons("speaking");
                        setVoiceUiStatus(ui.voice_speaking_now || "Speaking now...");
                        return true;
                    });
                })
                .catch(() => {
                    if (sessionId !== playbackSessionId) return false;
                    activeEngine = null;
                    updatePlaybackButtons("idle");
                    showVoiceUnavailableNotice(targetLang, document.getElementById("voice-unavailable-alert"));
                    return false;
                });
        };

        return playChunkAt(0);
    }

    /**
     * Speak text strictly in the requested language:
     * 1. Check browser speechSynthesis.getVoices() dynamically.
     * 2. If matched voice exists for targetLang -> use Web Speech API.
     * 3. Otherwise try server neural audio (/api/tts) for targetLang.
     * 4. Never silently substitute an incorrect language; show honest fallback notice if unavailable.
     */
    window.saathiSpeak = function (text, onEndCallback, langOverride) {
        const cleanText = (text || "").trim();
        if (!cleanText) return Promise.resolve(false);

        const targetLang = langOverride || currentUiLang;
        window.saathiStopSpeaking();
        const sessionId = playbackSessionId;

        lastSpokenText = cleanText;
        lastSpokenLang = targetLang;
        hideVoiceUnavailableNotices();

        const dispatchSpeech = () => {
            if (sessionId !== playbackSessionId) return Promise.resolve(false);

            const matchedVoice = findVoiceForLanguage(targetLang);
            if (matchedVoice && "speechSynthesis" in window) {
                speakWithBrowserVoice(cleanText, matchedVoice, targetLang, sessionId, onEndCallback);
                return Promise.resolve(true);
            }

            // Browser lacks a voice for this exact language -> use chunked + cached neural /api/tts in the exact same language
            return speakWithNeuralFallback(cleanText, targetLang, sessionId, onEndCallback);
        };

        if (voicesLoaded) {
            return dispatchSpeech();
        }

        updatePlaybackButtons("loading");
        setVoiceUiStatus(ui.voice_preparing || "Preparing voice...");
        return ensureVoicesLoaded().then(dispatchSpeech);
    };

    window.saathiRepeatLast = function () {
        if (lastSpokenText) {
            return window.saathiSpeak(lastSpokenText, null, lastSpokenLang || currentUiLang);
        }
        return Promise.resolve(false);
    };

    window.saathiSetSpeechRate = function (rate) {
        currentSpeechRate = rate;
        body.dataset.speechRate = String(rate);
        saveProfilePreferences({ speech_rate: rate }).catch(() => null);
    };

    window.saathiGetSpeechRate = function () {
        return currentSpeechRate;
    };

    window.saathiGetUi = function () {
        return ui;
    };

    // --- Wire Global Playback Controls ---
    const readPageBtn = document.getElementById("read-page-btn");
    if (readPageBtn) {
        readPageBtn.addEventListener("click", () => {
            const mainEl = document.getElementById("main-content");
            const textToRead = mainEl ? mainEl.innerText.replace(/\s+/g, " ").trim().slice(0, 2200) : "";
            if (textToRead) {
                window.saathiSpeak(textToRead, null, currentUiLang);
            }
        });
    }

    document.addEventListener("click", (event) => {
        if (event.target.closest(".saathi-ctrl-pause")) {
            window.saathiPauseSpeaking();
            return;
        }
        if (event.target.closest(".saathi-ctrl-resume")) {
            window.saathiResumeSpeaking();
            return;
        }
        if (event.target.closest(".saathi-ctrl-repeat")) {
            window.saathiRepeatLast();
            return;
        }
        if (event.target.closest(".saathi-ctrl-stop")) {
            window.saathiStopSpeaking();
            return;
        }
        const speakBtn = event.target.closest(".speak-target-btn");
        if (speakBtn && speakBtn.dataset.speakText) {
            window.saathiSpeak(speakBtn.dataset.speakText, null, currentUiLang);
        }
    });

    // --- Global Language Switcher (Always Available, Preserves Progress) ---
    const globalLangSelect = document.getElementById("global-language-select");
    if (globalLangSelect) {
        globalLangSelect.addEventListener("change", () => {
            const chosen = globalLangSelect.value;
            saveProfilePreferences({ language: chosen, sync_voice: true }).then(() => {
                window.location.reload();
            });
        });
    }

    // --- Font Size Controls ---
    const fontButtons = document.querySelectorAll("[data-set-font]");
    function applyFontScale(scale, persist = true) {
        body.classList.remove("font-normal", "font-large", "font-xlarge");
        body.classList.add("font-" + scale);
        body.dataset.fontScale = scale;

        fontButtons.forEach((btn) => {
            btn.classList.toggle("is-active", btn.dataset.setFont === scale);
        });

        if (persist) {
            saveProfilePreferences({ font_scale: scale }).catch(() => null);
        }
    }

    fontButtons.forEach((btn) => {
        btn.addEventListener("click", () => applyFontScale(btn.dataset.setFont, true));
    });

    // --- High Contrast Mode Toggle ---
    const contrastBtn = document.getElementById("toggle-contrast-btn");
    function applyHighContrast(enabled, persist = true) {
        body.classList.toggle("theme-high-contrast", enabled);
        body.dataset.highContrast = enabled ? "1" : "0";
        if (contrastBtn) {
            contrastBtn.classList.toggle("is-active", enabled);
            contrastBtn.setAttribute("aria-pressed", enabled ? "true" : "false");
        }
        window.dispatchEvent(new CustomEvent("saathiThemeChanged", { detail: { highContrast: enabled } }));
        if (persist) {
            saveProfilePreferences({ high_contrast: enabled }).catch(() => null);
        }
    }

    if (contrastBtn) {
        contrastBtn.addEventListener("click", () => {
            const nextState = !body.classList.contains("theme-high-contrast");
            applyHighContrast(nextState, true);
        });
    }

    // --- Multilingual Voice Assistant (Drawer + Dedicated /voice Page) ---
    const toggleVoicePanelBtn = document.getElementById("toggle-voice-panel-btn");
    const closeVoicePanelBtn = document.getElementById("close-voice-panel-btn");
    const voicePanel = document.getElementById("voice-assistant-panel");
    const voiceLangSelect = document.getElementById("voice-language-select");
    const pageVoiceLangSelect = document.getElementById("page-voice-lang-select");
    const pageVoiceLangBadge = document.getElementById("page-voice-lang-badge");
    const startMicBtn = document.getElementById("start-mic-btn");
    const pageMicBtn = document.getElementById("page-mic-btn");
    const voiceStatusText = document.getElementById("voice-status-text");
    const pageVoiceStatus = document.getElementById("page-voice-status");
    const voiceResponseBox = document.getElementById("voice-response-box");
    const voiceResponseText = document.getElementById("voice-response-text");
    const pageResponseCard = document.getElementById("page-response-card");
    const pageHeardText = document.getElementById("page-heard-text");
    const pageResponseText = document.getElementById("page-response-text");
    const voicePlayBtn = document.getElementById("voice-play-btn");
    const voiceRepeatBtn = document.getElementById("voice-repeat-btn");
    const pagePlayRespBtn = document.getElementById("page-play-resp-btn");
    const voiceTextForm = document.getElementById("voice-text-form");
    const voiceTextInput = document.getElementById("voice-text-input");
    const pageVoiceForm = document.getElementById("page-voice-form");
    const pageVoiceInput = document.getElementById("page-voice-input");
    const voiceAlertBox = document.getElementById("voice-unavailable-alert");
    const pageVoiceAlert = document.getElementById("page-voice-unavailable");

    function setVoiceLanguage(nextLang) {
        currentVoiceLang = nextLang;
        body.dataset.voiceLang = currentVoiceLang;
        body.dataset.voiceSpeechCode = getSpeechCode(currentVoiceLang);
        if (voiceLangSelect && voiceLangSelect.value !== currentVoiceLang) {
            voiceLangSelect.value = currentVoiceLang;
        }
        if (pageVoiceLangSelect && pageVoiceLangSelect.value !== currentVoiceLang) {
            pageVoiceLangSelect.value = currentVoiceLang;
        }
        if (pageVoiceLangBadge) {
            pageVoiceLangBadge.textContent = getLangNativeName(currentVoiceLang);
        }
        saveProfilePreferences({ voice_language: currentVoiceLang }).catch(() => null);
        updateVoiceAvailabilityBanner();
    }

    if (voiceLangSelect) {
        voiceLangSelect.addEventListener("change", () => setVoiceLanguage(voiceLangSelect.value));
    }
    if (pageVoiceLangSelect) {
        pageVoiceLangSelect.addEventListener("change", () => setVoiceLanguage(pageVoiceLangSelect.value));
        updateVoiceAvailabilityBanner();
    }

    function openVoicePanel() {
        if (!voicePanel) return;
        voicePanel.classList.remove("d-none");
        updateVoiceAvailabilityBanner();
        voicePanel.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }

    function executeVoiceAction(action) {
        if (!action) return;
        if (action.type === "font_scale") {
            applyFontScale(action.value, true);
        } else if (action.type === "toggle_contrast") {
            applyHighContrast(!body.classList.contains("theme-high-contrast"), true);
        } else if (action.type === "read_page" && readPageBtn) {
            readPageBtn.click();
        } else if (action.type === "navigate" && action.url) {
            window.location.href = action.url;
        }
    }

    function handleVoiceTranscript(transcript) {
        const cleanQuery = (transcript || "").trim();
        if (!cleanQuery) return;
        if (voiceStatusText) voiceStatusText.textContent = '"' + cleanQuery + '"';
        if (pageVoiceStatus) pageVoiceStatus.textContent = '"' + cleanQuery + '"';
        if (pageHeardText) {
            pageHeardText.textContent = '"' + cleanQuery + '"';
            pageHeardText.classList.remove("d-none");
        }

        fetch("/api/voice-intent", {
            method: "POST",
            headers: postHeaders(),
            body: JSON.stringify({ transcript: cleanQuery, voice_language: currentVoiceLang }),
        })
            .then((res) => res.json())
            .then((data) => {
                // Always display the spoken response clearly as text
                if (voiceResponseBox && voiceResponseText) {
                    voiceResponseText.textContent = data.reply;
                    voiceResponseBox.classList.remove("d-none");
                }
                if (pageResponseCard && pageResponseText) {
                    pageResponseText.textContent = data.reply;
                    pageResponseCard.classList.remove("d-none");
                }
                if (voiceRepeatBtn) {
                    voiceRepeatBtn.classList.remove("d-none");
                }

                const replyLang = data.voice_language || currentVoiceLang;
                window.saathiSpeak(data.reply, () => executeVoiceAction(data.action), replyLang).then((spoke) => {
                    if (!spoke && data.action) {
                        setTimeout(() => executeVoiceAction(data.action), 900);
                    }
                });
            })
            .catch(() => {
                if (voiceStatusText) voiceStatusText.textContent = ui.voice_panel_hint;
                if (pageVoiceStatus) pageVoiceStatus.textContent = ui.start_speaking;
            });
    }

    if (toggleVoicePanelBtn && voicePanel) {
        toggleVoicePanelBtn.addEventListener("click", () => {
            const willShow = voicePanel.classList.contains("d-none");
            voicePanel.classList.toggle("d-none");
            if (willShow) updateVoiceAvailabilityBanner();
        });
    }

    if (closeVoicePanelBtn && voicePanel) {
        closeVoicePanelBtn.addEventListener("click", () => {
            voicePanel.classList.add("d-none");
        });
    }

    document.querySelectorAll(".open-voice-mic-trigger").forEach((btn) => {
        btn.addEventListener("click", () => {
            openVoicePanel();
            if (startMicBtn) startMicBtn.focus();
        });
    });

    [voicePlayBtn, voiceRepeatBtn].filter(Boolean).forEach((btn) => {
        btn.addEventListener("click", () => {
            if (voiceResponseText && voiceResponseText.textContent) {
                window.saathiSpeak(voiceResponseText.textContent, null, currentVoiceLang);
            }
        });
    });

    if (pagePlayRespBtn) {
        pagePlayRespBtn.addEventListener("click", () => {
            if (pageResponseText && pageResponseText.textContent) {
                window.saathiSpeak(pageResponseText.textContent, null, currentVoiceLang);
            }
        });
    }

    function bindVoiceTextForm(formEl, inputEl) {
        if (!formEl || !inputEl) return;
        formEl.addEventListener("submit", (event) => {
            event.preventDefault();
            const q = inputEl.value.trim();
            if (q) {
                handleVoiceTranscript(q);
                inputEl.value = "";
            }
        });
    }
    bindVoiceTextForm(voiceTextForm, voiceTextInput);
    bindVoiceTextForm(pageVoiceForm, pageVoiceInput);

    document.querySelectorAll(".quick-voice-cmd, .page-suggested-btn").forEach((chip) => {
        chip.addEventListener("click", () => handleVoiceTranscript(chip.dataset.cmd));
    });

    function bindMicButton(micBtn, statusEl, alertEl, fallbackInput) {
        if (!micBtn) return;
        micBtn.addEventListener("click", () => {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            const showMicNotice = () => {
                if (alertEl) {
                    alertEl.textContent = ui.mic_unavailable_notice;
                    alertEl.classList.remove("d-none");
                }
                if (fallbackInput) fallbackInput.focus();
            };

            if (!SpeechRecognition) {
                showMicNotice();
                return;
            }

            const recognition = new SpeechRecognition();
            recognition.lang = getSpeechCode(currentVoiceLang);
            recognition.interimResults = false;
            recognition.maxAlternatives = 1;

            if (statusEl) statusEl.textContent = ui.listening_now;
            micBtn.disabled = true;
            micBtn.classList.add("is-listening");

            recognition.onresult = (event) => {
                const spoken = event.results[0][0].transcript;
                handleVoiceTranscript(spoken);
            };
            recognition.onerror = () => {
                showMicNotice();
            };
            recognition.onend = () => {
                micBtn.disabled = false;
                micBtn.classList.remove("is-listening");
            };
            try {
                recognition.start();
            } catch (_err) {
                micBtn.disabled = false;
                micBtn.classList.remove("is-listening");
                showMicNotice();
            }
        });
    }

    bindMicButton(startMicBtn, voiceStatusText, voiceAlertBox, voiceTextInput);
    bindMicButton(pageMicBtn, pageVoiceStatus, pageVoiceAlert, pageVoiceInput);

    // --- Show / Hide Password Buttons ---
    document.querySelectorAll(".toggle-password-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
            const target = document.querySelector(btn.dataset.target);
            if (!target) return;
            const isHidden = target.type === "password";
            target.type = isHidden ? "text" : "password";
            const icon = btn.querySelector("i");
            const span = btn.querySelector("span");
            if (icon) {
                icon.classList.toggle("fa-eye", !isHidden);
                icon.classList.toggle("fa-eye-slash", isHidden);
            }
            if (span) {
                span.textContent = isHidden ? (ui.hide_password || "Hide") : (ui.show_password || "Show");
            }
        });
    });

    // --- Combined Auth Gateway Tab Switching (Login <-> Register) ---
    const tabBtnLogin = document.getElementById("tab-btn-login");
    const tabBtnRegister = document.getElementById("tab-btn-register");
    const paneLogin = document.getElementById("pane-login");
    const paneRegister = document.getElementById("pane-register");

    function switchAuthTab(tabName) {
        if (!tabBtnLogin || !tabBtnRegister || !paneLogin || !paneRegister) return;
        const isRegister = tabName === "register";
        tabBtnLogin.classList.toggle("is-active", !isRegister);
        tabBtnLogin.setAttribute("aria-selected", !isRegister ? "true" : "false");
        tabBtnRegister.classList.toggle("is-active", isRegister);
        tabBtnRegister.setAttribute("aria-selected", isRegister ? "true" : "false");
        paneLogin.classList.toggle("d-none", isRegister);
        paneRegister.classList.toggle("d-none", !isRegister);
    }

    if (tabBtnLogin) tabBtnLogin.addEventListener("click", () => switchAuthTab("login"));
    if (tabBtnRegister) tabBtnRegister.addEventListener("click", () => switchAuthTab("register"));
    document.querySelectorAll(".switch-to-register-btn").forEach((b) => {
        b.addEventListener("click", () => switchAuthTab("register"));
    });
    document.querySelectorAll(".switch-to-login-btn").forEach((b) => {
        b.addEventListener("click", () => switchAuthTab("login"));
    });
})();
