/**
 * Digital Saathi - Multilingual Step-by-Step Lesson, Phone Simulator & Quiz
 */
(function () {
    "use strict";

    const dataEl = document.getElementById("lesson-data-json");
    if (!dataEl) return;

    const lesson = JSON.parse(dataEl.textContent);
    const ui = window.saathiGetUi ? window.saathiGetUi() : JSON.parse(document.getElementById("saathi-ui-json").textContent);
    const simText = ui.sim || {};
    const steps = lesson.steps || [];
    const quiz = lesson.quiz || [];
    let currentStep = 0;

    // Elements
    const stepCounter = document.getElementById("step-counter");
    const stepPills = document.getElementById("step-pills");
    const stepVisualBadge = document.getElementById("step-visual-badge");
    const stepIllustrationBox = document.getElementById("step-illustration-box");
    const stepProgressBar = document.getElementById("step-progress-bar");
    const stepTitle = document.getElementById("step-title");
    const stepBody = document.getElementById("step-body");
    const stepTip = document.getElementById("step-tip");
    const simPrompt = document.getElementById("sim-prompt");
    const simScreen = document.getElementById("phone-sim-screen");

    const prevBtn = document.getElementById("prev-step-btn");
    const nextBtn = document.getElementById("next-step-btn");
    const openQuizBtn = document.getElementById("open-quiz-btn");
    const markCompleteBtn = document.getElementById("mark-lesson-complete-btn");
    const markedNotice = document.getElementById("lesson-marked-notice");
    const readStepBtn = document.getElementById("read-step-btn");
    const readFullLessonBtn = document.getElementById("read-full-lesson-btn");
    const lessonRepeatBtn = document.getElementById("lesson-repeat-btn");
    const slowerVoiceBtn = document.getElementById("slower-voice-btn");
    const voiceSpeedLabel = document.getElementById("voice-speed-label");

    const stageContainer = document.getElementById("lesson-stage-container");
    const quizSection = document.getElementById("lesson-quiz-section");
    const backToStepsBtn = document.getElementById("back-to-steps-btn");
    const quizContainer = document.getElementById("quiz-questions-container");
    const submitQuizBtn = document.getElementById("submit-quiz-btn");
    const quizResultBox = document.getElementById("quiz-result-box");
    const doneBadge = document.getElementById("lesson-done-badge");

    const selectedAnswers = {};

    const simState = {
        wifiOn: false,
        volume: 60,
        textSizeLarge: false,
        chatMessages: [simText.initial_chat || "Namaste! Did you reach home?"],
        upiNotice: simText.upi_default || "Tap a button below to practice safely.",
        scamFeedback: simText.scam_default || "Tap a sample message below to check it.",
        serviceResult: simText.services_default || "Tap any service below to see how Maps helps.",
        healthResult: simText.health_default || "Tap any option above to practice safe digital health steps.",
        shoppingResult: simText.shopping_default || "Compare safe shopping options below.",
        mapsResult: simText.maps_default || "Try searching nearby places or starting spoken guidance.",
        cloudResult: simText.cloud_default || "Practice backing up cherished photos and PDFs safely.",
        mediaResult: simText.media_default || "Practice comfortable playback and ad-skipping.",
    };

    function renderSimulator(type) {
        if (!simScreen) return;

        if (type === "phone_controls") {
            const sizeLabel = simState.textSizeLarge ? (simText.size_large || "Large") : (simText.size_normal || "Normal");
            simScreen.innerHTML = `
                <div class="fw-bold mb-2 pb-2 border-bottom">${simText.wifi_settings || "Quick Phone Settings"}</div>
                <div class="d-grid gap-2">
                    <button type="button" id="sim-wifi-btn" class="btn btn-lg ${simState.wifiOn ? "btn-success" : "btn-outline-dark"} fw-bold">
                        <i class="fa-solid fa-wifi me-2"></i>${simState.wifiOn ? (simText.wifi_connected || "Wi-Fi: ON") : (simText.wifi_off || "Wi-Fi: OFF")}
                    </button>
                    <div class="p-2 border rounded bg-light">
                        <div class="fw-bold mb-1">${simText.volume || "Volume"}: ${simState.volume}%</div>
                        <div class="d-flex gap-2">
                            <button type="button" id="sim-vol-down" class="btn btn-outline-dark flex-fill fw-bold">${simText.quieter || "- Quieter"}</button>
                            <button type="button" id="sim-vol-up" class="btn btn-outline-dark flex-fill fw-bold">${simText.louder || "+ Louder"}</button>
                        </div>
                    </div>
                    <div class="p-2 border rounded bg-light">
                        <div class="fw-bold mb-1">${simText.screen_text_size || "Screen Text Size"}: ${sizeLabel}</div>
                        <button type="button" id="sim-text-btn" class="btn btn-primary w-100 fw-bold">${simText.make_text_bigger || "Make Sample Text Bigger"}</button>
                    </div>
                    <p id="sim-sample-preview" class="mb-0 mt-1 p-2 rounded border ${simState.textSizeLarge ? "fs-4" : "fs-6"}">
                        ${simText.sample_msg || "Sample message"}
                    </p>
                </div>
            `;
            document.getElementById("sim-wifi-btn").onclick = () => {
                simState.wifiOn = !simState.wifiOn;
                renderSimulator(type);
            };
            document.getElementById("sim-vol-up").onclick = () => {
                simState.volume = Math.min(100, simState.volume + 10);
                renderSimulator(type);
            };
            document.getElementById("sim-vol-down").onclick = () => {
                simState.volume = Math.max(0, simState.volume - 10);
                renderSimulator(type);
            };
            document.getElementById("sim-text-btn").onclick = () => {
                simState.textSizeLarge = !simState.textSizeLarge;
                renderSimulator(type);
            };
        } else if (type === "whatsapp_sim") {
            const msgHtml = simState.chatMessages
                .map((m) => `<div class="p-2 mb-2 rounded bg-success-subtle border border-success">${m}</div>`)
                .join("");
            simScreen.innerHTML = `
                <div class="d-flex align-items-center justify-content-between pb-2 mb-2 border-bottom">
                    <strong><i class="fa-solid fa-user-circle me-1"></i>${simText.daughter_name || "Daughter (Meera)"}</strong>
                    <button type="button" id="sim-vcall-btn" class="btn btn-sm btn-success fw-bold">
                        <i class="fa-solid fa-video me-1"></i>${simText.video_call || "Video Call"}
                    </button>
                </div>
                <div style="min-height: 120px; max-height: 150px; overflow-y: auto;" class="mb-2">${msgHtml}</div>
                <div class="d-grid gap-2">
                    <button type="button" id="sim-voice-btn" class="btn btn-primary fw-bold">
                        <i class="fa-solid fa-microphone me-1"></i>${simText.send_voice_note || "Send Voice Note"}
                    </button>
                    <button type="button" id="sim-hi-btn" class="btn btn-outline-success fw-bold">
                        ${simText.send_greeting || "Send Greeting"}
                    </button>
                </div>
            `;
            document.getElementById("sim-vcall-btn").onclick = () => {
                simState.chatMessages.push(simText.vcall_msg || "Practice Video Call started!");
                renderSimulator(type);
            };
            document.getElementById("sim-voice-btn").onclick = () => {
                simState.chatMessages.push(simText.voice_sent_msg || "Voice Message Sent!");
                renderSimulator(type);
            };
            document.getElementById("sim-hi-btn").onclick = () => {
                simState.chatMessages.push(simText.greeting_sent_msg || "You: Yes, I am fine!");
                renderSimulator(type);
            };
        } else if (type === "upi_sim") {
            simScreen.innerHTML = `
                <div class="fw-bold mb-2 pb-2 border-bottom text-success">
                    <i class="fa-solid fa-indian-rupee-sign me-1"></i>${simText.upi_trainer_title || "Practice UPI Trainer"}
                </div>
                <div class="p-2 mb-2 rounded border bg-light">
                    <div><strong>${simText.shop_label || "Shop:"}</strong> ${simText.shop_name || "Annapurna Medical Store"}</div>
                    <div><strong>${simText.amount_label || "Amount:"}</strong> ₹150</div>
                </div>
                <div class="d-grid gap-2 mb-2">
                    <button type="button" id="sim-upi-pay" class="btn btn-primary fw-bold">${simText.check_shop_btn || "Check Shop & Amount"}</button>
                    <button type="button" id="sim-upi-trap" class="btn btn-outline-danger fw-bold">${simText.trap_btn || "Enter PIN to Get ₹500"}</button>
                </div>
                <div class="p-2 rounded border bg-warning-subtle fw-bold">${simState.upiNotice}</div>
            `;
            document.getElementById("sim-upi-pay").onclick = () => {
                simState.upiNotice = simText.upi_good || "Good check!";
                renderSimulator(type);
            };
            document.getElementById("sim-upi-trap").onclick = () => {
                simState.upiNotice = simText.upi_trap || "STOP! SCAM!";
                renderSimulator(type);
            };
        } else if (type === "scam_sim") {
            simScreen.innerHTML = `
                <div class="fw-bold mb-2 pb-2 border-bottom text-danger">
                    <i class="fa-solid fa-shield-halved me-1"></i>${simText.scam_spotter_title || "Mini Scam Spotter"}
                </div>
                <div class="d-grid gap-2 mb-2">
                    <button type="button" id="sim-scam-1" class="btn btn-outline-danger fw-bold text-start">${simText.scam_btn_1 || "Scam SMS"}</button>
                    <button type="button" id="sim-scam-2" class="btn btn-outline-success fw-bold text-start">${simText.scam_btn_2 || "Safe SMS"}</button>
                </div>
                <div class="p-2 rounded border bg-light fw-bold">${simState.scamFeedback}</div>
            `;
            document.getElementById("sim-scam-1").onclick = () => {
                simState.scamFeedback = simText.scam_res_1 || "DANGER!";
                renderSimulator(type);
            };
            document.getElementById("sim-scam-2").onclick = () => {
                simState.scamFeedback = simText.scam_res_2 || "SAFE!";
                renderSimulator(type);
            };
        } else if (type === "health_sim") {
            simScreen.innerHTML = `
                <div class="fw-bold mb-2 pb-2 border-bottom text-danger">
                    <i class="fa-solid fa-heart-pulse me-1"></i>${simText.health_title || "Digital Health Trainer"}
                </div>
                <div class="d-grid gap-2 mb-2">
                    <button type="button" id="sim-hlt-book" class="btn btn-outline-primary fw-bold text-start">
                        <i class="fa-solid fa-calendar-check me-1"></i>${simText.health_book_btn || "Book 10:30 AM Consult"}
                    </button>
                    <button type="button" id="sim-hlt-pdf" class="btn btn-outline-success fw-bold text-start">
                        <i class="fa-solid fa-file-medical me-1"></i>${simText.health_pdf_btn || "Download Lab Report PDF"}
                    </button>
                    <button type="button" id="sim-hlt-verify" class="btn btn-outline-dark fw-bold text-start">
                        <i class="fa-solid fa-shield-heart me-1"></i>${simText.health_verify_btn || "Check Hospital (.gov.in)"}
                    </button>
                </div>
                <div class="p-2 rounded border bg-light fw-bold">${simState.healthResult}</div>
            `;
            document.getElementById("sim-hlt-book").onclick = () => {
                simState.healthResult = simText.health_book_res || "Appointment booked!";
                renderSimulator(type);
            };
            document.getElementById("sim-hlt-pdf").onclick = () => {
                simState.healthResult = simText.health_pdf_res || "Lab Report PDF saved!";
                renderSimulator(type);
            };
            document.getElementById("sim-hlt-verify").onclick = () => {
                simState.healthResult = simText.health_verify_res || "Verified .gov.in portal!";
                renderSimulator(type);
            };
        } else if (type === "shopping_sim") {
            simScreen.innerHTML = `
                <div class="fw-bold mb-2 pb-2 border-bottom text-warning">
                    <i class="fa-solid fa-bag-shopping me-1"></i>${simText.shopping_title || "Safe Shopping Trainer"}
                </div>
                <div class="d-grid gap-2 mb-2">
                    <button type="button" id="sim-shp-safe" class="btn btn-outline-success fw-bold text-start">
                        <i class="fa-solid fa-star me-1"></i>${simText.shopping_safe_btn || "Trusted Store (4.8 Stars)"}
                    </button>
                    <button type="button" id="sim-shp-cod" class="btn btn-outline-primary fw-bold text-start">
                        <i class="fa-solid fa-hand-holding-dollar me-1"></i>${simText.shopping_cod_btn || "Cash on Delivery (COD)"}
                    </button>
                    <button type="button" id="sim-shp-trap" class="btn btn-outline-danger fw-bold text-start">
                        <i class="fa-solid fa-triangle-exclamation me-1"></i>${simText.shopping_trap_btn || "89% Off Unknown Link"}
                    </button>
                </div>
                <div class="p-2 rounded border bg-light fw-bold">${simState.shoppingResult}</div>
            `;
            document.getElementById("sim-shp-safe").onclick = () => {
                simState.shoppingResult = simText.shopping_safe_res || "Trusted store selected!";
                renderSimulator(type);
            };
            document.getElementById("sim-shp-cod").onclick = () => {
                simState.shoppingResult = simText.shopping_cod_res || "Cash on Delivery chosen!";
                renderSimulator(type);
            };
            document.getElementById("sim-shp-trap").onclick = () => {
                simState.shoppingResult = simText.shopping_trap_res || "Careful! Likely scam link!";
                renderSimulator(type);
            };
        } else if (type === "maps_sim") {
            simScreen.innerHTML = `
                <div class="fw-bold mb-2 pb-2 border-bottom text-primary">
                    <i class="fa-solid fa-map-location-dot me-1"></i>${simText.maps_title || "Maps & Navigation Trainer"}
                </div>
                <div class="d-grid gap-2 mb-2">
                    <button type="button" id="sim-map-pharm" class="btn btn-outline-primary fw-bold text-start">
                        <i class="fa-solid fa-kit-medical me-1"></i>${simText.maps_pharmacy_btn || "Find Nearest Pharmacy"}
                    </button>
                    <button type="button" id="sim-map-voice" class="btn btn-outline-success fw-bold text-start">
                        <i class="fa-solid fa-volume-high me-1"></i>${simText.maps_voice_btn || "Start Spoken Directions"}
                    </button>
                    <button type="button" id="sim-map-share" class="btn btn-outline-dark fw-bold text-start">
                        <i class="fa-solid fa-people-roof me-1"></i>${simText.maps_share_btn || "Share Live Location"}
                    </button>
                </div>
                <div class="p-2 rounded border bg-light fw-bold">${simState.mapsResult}</div>
            `;
            document.getElementById("sim-map-pharm").onclick = () => {
                simState.mapsResult = simText.maps_pharmacy_res || "Annapurna Pharmacy - 450m away.";
                renderSimulator(type);
            };
            document.getElementById("sim-map-voice").onclick = () => {
                simState.mapsResult = simText.maps_voice_res || "Voice guidance ON.";
                renderSimulator(type);
            };
            document.getElementById("sim-map-share").onclick = () => {
                simState.mapsResult = simText.maps_share_res || "Shared with Family safely.";
                renderSimulator(type);
            };
        } else if (type === "cloud_sim") {
            simScreen.innerHTML = `
                <div class="fw-bold mb-2 pb-2 border-bottom text-primary">
                    <i class="fa-solid fa-cloud-arrow-up me-1"></i>${simText.cloud_title || "Cloud & Documents Trainer"}
                </div>
                <div class="d-grid gap-2 mb-2">
                    <button type="button" id="sim-cld-photo" class="btn btn-outline-primary fw-bold text-start">
                        <i class="fa-solid fa-image me-1"></i>${simText.cloud_photo_btn || "Back Up Family Photo"}
                    </button>
                    <button type="button" id="sim-cld-pdf" class="btn btn-outline-success fw-bold text-start">
                        <i class="fa-solid fa-folder-open me-1"></i>${simText.cloud_pdf_btn || "Save Pension PDF"}
                    </button>
                    <button type="button" id="sim-cld-wifi" class="btn btn-outline-dark fw-bold text-start">
                        <i class="fa-solid fa-wifi me-1"></i>${simText.cloud_wifi_btn || "Backup Only Over Wi-Fi"}
                    </button>
                </div>
                <div class="p-2 rounded border bg-light fw-bold">${simState.cloudResult}</div>
            `;
            document.getElementById("sim-cld-photo").onclick = () => {
                simState.cloudResult = simText.cloud_photo_res || "Photo backed up!";
                renderSimulator(type);
            };
            document.getElementById("sim-cld-pdf").onclick = () => {
                simState.cloudResult = simText.cloud_pdf_res || "PDF saved neatly!";
                renderSimulator(type);
            };
            document.getElementById("sim-cld-wifi").onclick = () => {
                simState.cloudResult = simText.cloud_wifi_res || "Wi-Fi backup ON!";
                renderSimulator(type);
            };
        } else if (type === "media_sim") {
            simScreen.innerHTML = `
                <div class="fw-bold mb-2 pb-2 border-bottom text-primary">
                    <i class="fa-solid fa-tv me-1"></i>${simText.media_title || "Learning & Entertainment Player"}
                </div>
                <div class="d-grid gap-2 mb-2">
                    <button type="button" id="sim-med-play" class="btn btn-outline-primary fw-bold text-start">
                        <i class="fa-solid fa-circle-play me-1"></i>${simText.media_play_btn || "Play / Pause Morning Talk"}
                    </button>
                    <button type="button" id="sim-med-cc" class="btn btn-outline-success fw-bold text-start">
                        <i class="fa-solid fa-closed-captioning me-1"></i>${simText.media_cc_btn || "Toggle Subtitles [CC]"}
                    </button>
                    <button type="button" id="sim-med-skip" class="btn btn-outline-dark fw-bold text-start">
                        <i class="fa-solid fa-forward-step me-1"></i>${simText.media_skip_btn || "Skip Ad Safely"}
                    </button>
                </div>
                <div class="p-2 rounded border bg-light fw-bold">${simState.mediaResult}</div>
            `;
            document.getElementById("sim-med-play").onclick = () => {
                simState.mediaResult = simText.media_play_res || "Playing Morning Yoga!";
                renderSimulator(type);
            };
            document.getElementById("sim-med-cc").onclick = () => {
                simState.mediaResult = simText.media_cc_res || "Subtitles [CC] visible!";
                renderSimulator(type);
            };
            document.getElementById("sim-med-skip").onclick = () => {
                simState.mediaResult = simText.media_skip_res || "Ad skipped safely!";
                renderSimulator(type);
            };
        } else {
            simScreen.innerHTML = `
                <div class="fw-bold mb-2 pb-2 border-bottom text-primary">
                    <i class="fa-solid fa-compass me-1"></i>${simText.services_title || "Everyday Services"}
                </div>
                <div class="d-grid gap-2 mb-2">
                    <button type="button" id="sim-srv-map" class="btn btn-outline-primary fw-bold">
                        <i class="fa-solid fa-location-dot me-1"></i>${simText.find_pharmacy_btn || "Find Pharmacy"}
                    </button>
                    <button type="button" id="sim-srv-gov" class="btn btn-outline-success fw-bold">
                        <i class="fa-solid fa-landmark me-1"></i>${simText.check_gov_btn || "Check .gov.in"}
                    </button>
                </div>
                <div class="p-2 rounded border bg-light fw-bold">${simState.serviceResult}</div>
            `;
            document.getElementById("sim-srv-map").onclick = () => {
                simState.serviceResult = simText.services_map_res || "Found HealthPlus Pharmacy.";
                renderSimulator(type);
            };
            document.getElementById("sim-srv-gov").onclick = () => {
                simState.serviceResult = simText.services_gov_res || "digilocker.gov.in";
                renderSimulator(type);
            };
        }
    }

    const SIM_ICONS = {
        phone_controls: "fa-sliders",
        wifi_settings: "fa-wifi",
        calling_keypad: "fa-phone",
        whatsapp_sim: "fa-comments",
        whatsapp_chat: "fa-comments",
        upi_sim: "fa-qrcode",
        upi_scanner: "fa-qrcode",
        scam_sim: "fa-shield-halved",
        scam_inspector: "fa-shield-halved",
        services_sim: "fa-landmark",
        gov_services: "fa-landmark",
        health_sim: "fa-heart-pulse",
        shopping_sim: "fa-bag-shopping",
        maps_sim: "fa-map-location-dot",
        cloud_sim: "fa-cloud-arrow-up",
        media_sim: "fa-tv",
    };

    function renderStepIllustration(type, stepTitleText) {
        if (!stepIllustrationBox) return;
        const themeColorMap = {
            phone_controls: ["#3346A8", "#EFF6FF"],
            whatsapp_sim: ["#369B76", "#E8F6F0"],
            upi_sim: ["#F4A261", "#FFF3E8"],
            scam_sim: ["#C53030", "#FDECEC"],
            services_sim: ["#2563EB", "#EFF6FF"],
            health_sim: ["#C53030", "#FFF1F2"],
            shopping_sim: ["#D97706", "#FFFBEB"],
            maps_sim: ["#0F766E", "#ECFEFF"],
            cloud_sim: ["#173B80", "#F4F7FF"],
            media_sim: ["#6D28D9", "#F5F3FF"],
        };
        const [fg, bg] = themeColorMap[type] || themeColorMap.phone_controls;
        const iconCls = SIM_ICONS[type] || "fa-hand-pointer";
        stepIllustrationBox.innerHTML = `
            <div class="d-flex align-items-center justify-content-center gap-4 flex-wrap">
                <svg viewBox="0 0 180 78" width="160" height="70" xmlns="http://www.w3.org/2000/svg">
                    <rect x="4" y="4" width="172" height="70" rx="16" fill="${bg}" stroke="${fg}" stroke-width="2"/>
                    <circle cx="44" cy="39" r="22" fill="${fg}" opacity="0.16"/>
                    <circle cx="44" cy="39" r="14" fill="${fg}"/>
                    <path d="M38 39 L42 43 L50 34" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round"/>
                    <rect x="78" y="22" width="80" height="10" rx="5" fill="${fg}"/>
                    <rect x="78" y="40" width="58" height="8" rx="4" fill="${fg}" opacity="0.45"/>
                    <rect x="78" y="54" width="40" height="6" rx="3" fill="#369B76" opacity="0.7"/>
                </svg>
                <div class="text-start">
                    <div class="fw-bold" style="color: ${fg}; font-size: 1.05em;">
                        <i class="fa-solid ${iconCls} me-2" aria-hidden="true"></i>${stepTitleText || ui.safe_practice_phone}
                    </div>
                    <small class="ds-muted">${simPrompt ? simPrompt.textContent : ""}</small>
                </div>
            </div>
        `;
    }

    function renderStepPills(activeIndex) {
        if (!stepPills) return;
        stepPills.innerHTML = "";
        steps.forEach((_s, idx) => {
            const pill = document.createElement("button");
            pill.type = "button";
            pill.className = "a11y-btn" + (idx === activeIndex ? " is-active" : "");
            pill.style.minHeight = "40px";
            pill.style.padding = "6px 14px";
            pill.setAttribute("role", "tab");
            pill.setAttribute("aria-selected", idx === activeIndex ? "true" : "false");
            pill.textContent = String(idx + 1);
            pill.addEventListener("click", () => renderStep(idx));
            stepPills.appendChild(pill);
        });
    }

    function renderStep(index) {
        currentStep = index;
        const step = steps[index];
        if (!step) return;

        stepCounter.textContent = (ui.step_x_of_y || "Step {current} of {total}")
            .replace("{current}", index + 1)
            .replace("{total}", steps.length);
        renderStepPills(index);
        if (stepVisualBadge) {
            const iconClass = SIM_ICONS[step.simulator_type] || "fa-hand-pointer";
            stepVisualBadge.innerHTML = `<i class="fa-solid ${iconClass}" aria-hidden="true"></i>`;
        }
        const pct = Math.round(((index + 1) / steps.length) * 100);
        stepProgressBar.style.width = pct + "%";

        stepTitle.textContent = step.title;
        stepBody.textContent = step.body;
        stepTip.textContent = step.tip;
        if (simPrompt && step.simulator_prompt) {
            simPrompt.textContent = step.simulator_prompt;
        }
        renderStepIllustration(step.simulator_type || "phone_controls", step.title);
        renderSimulator(step.simulator_type || "phone_controls");

        prevBtn.disabled = index === 0;
        const isLast = index === steps.length - 1;
        nextBtn.classList.toggle("d-none", isLast);
        openQuizBtn.classList.toggle("d-none", !isLast);

        const headers = { "Content-Type": "application/json" };
        if (window.saathiGetCsrfToken) headers["X-CSRFToken"] = window.saathiGetCsrfToken();

        fetch("/api/progress/lesson", {
            method: "POST",
            headers: headers,
            body: JSON.stringify({ lesson_id: lesson.id, last_step: index, completed: false }),
        }).catch(() => null);
    }

    if (markCompleteBtn) {
        markCompleteBtn.addEventListener("click", () => {
            const headers = { "Content-Type": "application/json" };
            if (window.saathiGetCsrfToken) headers["X-CSRFToken"] = window.saathiGetCsrfToken();
            markCompleteBtn.disabled = true;
            fetch("/api/progress/lesson", {
                method: "POST",
                headers: headers,
                body: JSON.stringify({ lesson_id: lesson.id, last_step: currentStep, completed: true }),
            })
                .then((res) => res.json())
                .then((data) => {
                    if (data && (data.ok || data.status === "ok")) {
                        if (doneBadge) doneBadge.classList.remove("d-none");
                        markCompleteBtn.classList.remove("btn-saathi-outline");
                        markCompleteBtn.classList.add("btn-saathi-success");
                        const labelSpan = markCompleteBtn.querySelector("span");
                        if (labelSpan) labelSpan.textContent = ui.completed_badge || "Completed";
                        if (markedNotice) markedNotice.classList.remove("d-none");
                    }
                })
                .catch(() => null)
                .finally(() => {
                    markCompleteBtn.disabled = false;
                });
        });
    }

    if (prevBtn) {
        prevBtn.addEventListener("click", () => {
            if (currentStep > 0) renderStep(currentStep - 1);
        });
    }

    if (nextBtn) {
        nextBtn.addEventListener("click", () => {
            if (currentStep < steps.length - 1) renderStep(currentStep + 1);
        });
    }

    if (readStepBtn) {
        readStepBtn.addEventListener("click", () => {
            const step = steps[currentStep];
            if (step && window.saathiSpeak) {
                window.saathiSpeak(`${step.title}. ${step.body} ${ui.helpful_tip}: ${step.tip}`);
            }
        });
    }

    if (readFullLessonBtn) {
        readFullLessonBtn.addEventListener("click", () => {
            const allText = [lesson.title, lesson.summary]
                .concat(steps.map((s) => `${s.title}. ${s.body} ${ui.helpful_tip}: ${s.tip}`))
                .join(" ");
            if (window.saathiSpeak) {
                window.saathiSpeak(allText);
            }
        });
    }

    if (slowerVoiceBtn && voiceSpeedLabel) {
        slowerVoiceBtn.addEventListener("click", () => {
            const cur = window.saathiGetSpeechRate ? window.saathiGetSpeechRate() : 0.9;
            const nextRate = cur < 0.95 ? 1.0 : 0.8;
            if (window.saathiSetSpeechRate) window.saathiSetSpeechRate(nextRate);
            voiceSpeedLabel.textContent = nextRate < 0.95 ? ui.slow_voice : ui.normal_voice;
        });
    }

    // --- Quiz Rendering & Submission ---
    function renderQuiz() {
        quizContainer.innerHTML = "";
        quiz.forEach((q, qIdx) => {
            const wrapper = document.createElement("div");
            wrapper.className = "mb-4 pb-3 border-bottom";
            wrapper.dataset.qid = q.id;

            const qHeading = document.createElement("h3");
            qHeading.className = "mb-3";
            qHeading.textContent = `${qIdx + 1}. ${q.question}`;
            wrapper.appendChild(qHeading);

            q.options.forEach((optText, optIdx) => {
                const btn = document.createElement("button");
                btn.type = "button";
                btn.className = "quiz-option-btn";
                btn.dataset.qid = q.id;
                btn.dataset.optIndex = String(optIdx);
                btn.innerHTML = `<span class="badge rounded-pill bg-secondary px-3 py-2">${String.fromCharCode(65 + optIdx)}</span><span>${optText}</span>`;

                btn.addEventListener("click", () => {
                    selectedAnswers[q.id] = optIdx;
                    wrapper.querySelectorAll(".quiz-option-btn").forEach((b) => b.classList.remove("selected"));
                    btn.classList.add("selected");
                });
                wrapper.appendChild(btn);
            });

            const feedbackEl = document.createElement("div");
            feedbackEl.id = "feedback-" + q.id;
            feedbackEl.className = "mt-2 fw-bold d-none";
            wrapper.appendChild(feedbackEl);

            quizContainer.appendChild(wrapper);
        });
    }

    if (openQuizBtn) {
        openQuizBtn.addEventListener("click", () => {
            stageContainer.classList.add("d-none");
            quizSection.classList.remove("d-none");
            renderQuiz();
            quizSection.scrollIntoView({ behavior: "smooth" });
        });
    }

    if (backToStepsBtn) {
        backToStepsBtn.addEventListener("click", () => {
            quizSection.classList.add("d-none");
            stageContainer.classList.remove("d-none");
        });
    }

    if (submitQuizBtn) {
        submitQuizBtn.addEventListener("click", () => {
            const headers = { "Content-Type": "application/json" };
            if (window.saathiGetCsrfToken) headers["X-CSRFToken"] = window.saathiGetCsrfToken();

            fetch("/api/progress/quiz", {
                method: "POST",
                headers: headers,
                body: JSON.stringify({ lesson_id: lesson.id, answers: selectedAnswers }),
            })
                .then((res) => res.json())
                .then((data) => {
                    (data.results || []).forEach((item) => {
                        const wrapper = quizContainer.querySelector(`[data-qid="${item.id}"]`);
                        if (!wrapper) return;
                        wrapper.querySelectorAll(".quiz-option-btn").forEach((btn) => {
                            const idx = Number(btn.dataset.optIndex);
                            btn.classList.remove("correct", "wrong");
                            if (idx === item.correct_index) {
                                btn.classList.add("correct");
                            } else if (selectedAnswers[item.id] === idx && !item.correct) {
                                btn.classList.add("wrong");
                            }
                        });
                        const fb = document.getElementById("feedback-" + item.id);
                        if (fb) {
                            const prefix = item.correct ? ui.correct_prefix : ui.good_try_prefix;
                            fb.textContent = prefix + item.explanation;
                            fb.className = `mt-2 p-3 rounded-3 fw-bold ${item.correct ? "verdict-safe" : "verdict-caution"}`;
                        }
                    });

                    if (doneBadge) doneBadge.classList.remove("d-none");

                    const scoredTitle = (ui.you_scored || "You Scored {score} out of {total} ({pct}%)")
                        .replace("{score}", data.score)
                        .replace("{total}", data.total)
                        .replace("{pct}", data.percentage);

                    quizResultBox.className = "mt-4 verdict-safe";
                    quizResultBox.innerHTML = `
                        <h3 class="mb-2"><i class="fa-solid fa-award me-2"></i>${scoredTitle}</h3>
                        <p class="mb-3">${data.encouragement}</p>
                        <div class="d-flex flex-wrap gap-2">
                            <a href="/module/${lesson.module_slug}" class="btn-saathi btn-saathi-primary">${ui.back_to_module} ${lesson.module_title}</a>
                            <a href="/progress" class="btn-saathi btn-saathi-outline">${ui.see_progress_charts}</a>
                        </div>
                    `;

                    if (window.saathiSpeak) {
                        window.saathiSpeak(`${scoredTitle}. ${data.encouragement}`);
                    }
                });
        });
    }

    // --- Multilingual Video-Based Learning Controls (Language Selector, Voice-Over, Player API, No Autoplay) ---
    const videoCard = document.getElementById("lesson-video-card");
    const videoDataEl = document.getElementById("lesson-video-json");
    let activeVideoData = videoDataEl ? JSON.parse(videoDataEl.textContent) : null;
    let ytMuted = false;

    const heroWatchVideoBtn = document.getElementById("hero-watch-video-btn");
    const watchVideoBtn = document.getElementById("watch-video-btn");
    const videoThumbTrigger = document.getElementById("video-thumbnail-trigger");
    const videoPreviewRow = document.getElementById("video-preview-row");
    const videoPlayerWrap = document.getElementById("video-player-wrap");
    const videoFrameBox = document.getElementById("video-embed-frame-box");
    const youtubeIframe = document.getElementById("lesson-youtube-iframe");
    const videoFullscreenBtn = document.getElementById("video-fullscreen-btn");
    const hideVideoBtn = document.getElementById("hide-video-btn");

    const ytCtrlPlay = document.getElementById("yt-ctrl-play");
    const ytCtrlPause = document.getElementById("yt-ctrl-pause");
    const ytCtrlMute = document.getElementById("yt-ctrl-mute");
    const ytCtrlMuteText = document.getElementById("yt-ctrl-mute-text");
    const videoVoiceoverBtn = document.getElementById("video-voiceover-btn");
    const videoPreviewVoiceoverBtn = document.getElementById("video-preview-voiceover-btn");

    function sendYtCommand(funcName) {
        if (!youtubeIframe || !youtubeIframe.contentWindow) return;
        youtubeIframe.contentWindow.postMessage(
            JSON.stringify({ event: "command", func: funcName, args: [] }),
            "*"
        );
    }

    function applyVideoData(vData) {
        activeVideoData = vData;
        const previewThumb = document.getElementById("video-preview-thumb");
        const previewTitle = document.getElementById("video-preview-title");
        const previewChannel = document.getElementById("video-preview-channel");
        const openYtLink = document.getElementById("open-youtube-link");
        const playerYtLink = document.getElementById("video-player-youtube-link");
        const statusMsg = document.getElementById("video-status-msg");
        const modeBadge = document.getElementById("video-mode-badge");
        const modeBadgeText = document.getElementById("video-mode-badge-text");
        const subtitlesHeading = document.querySelector("#video-subtitles-heading span");
        const subtitleLinesEl = document.getElementById("video-subtitle-lines");

        if (previewThumb) {
            previewThumb.src = vData.thumbnail_url;
            previewThumb.alt = vData.title;
        }
        if (previewTitle) previewTitle.textContent = vData.title;
        if (previewChannel) {
            previewChannel.innerHTML = `<i class="fa-solid fa-circle-play me-1 text-primary" aria-hidden="true"></i> <span>${vData.channel_name} (${vData.source_language_name})</span>`;
        }
        if (openYtLink) openYtLink.href = vData.watch_url;
        if (playerYtLink) playerYtLink.href = vData.watch_url;
        if (statusMsg) statusMsg.textContent = vData.status_message;

        if (modeBadge && modeBadgeText) {
            const isNative = vData.fallback_mode === "native";
            modeBadge.style.backgroundColor = isNative ? "var(--ds-success-soft)" : "var(--ds-accent-soft)";
            modeBadge.style.color = isNative ? "var(--ds-success)" : "var(--ds-warning)";
            modeBadgeText.textContent = isNative
                ? (ui.video_native_badge || "Video in {lang_name}").replace("{lang_name}", vData.selected_language_name)
                : vData.status_message;
        }

        document.querySelectorAll(".video-voiceover-label").forEach((el) => {
            el.textContent = vData.voiceover_label;
        });

        if (subtitlesHeading) subtitlesHeading.textContent = vData.subtitles_heading;
        if (subtitleLinesEl) {
            subtitleLinesEl.innerHTML = "";
            (vData.subtitle_lines || []).forEach((line) => {
                const li = document.createElement("li");
                li.style.fontSize = "1.05em";
                li.style.lineHeight = "1.6";
                const strong = document.createElement("strong");
                strong.textContent = line.title + ": ";
                li.appendChild(strong);
                li.appendChild(document.createTextNode(line.text));
                subtitleLinesEl.appendChild(li);
            });
        }

        if (youtubeIframe) {
            youtubeIframe.dataset.src = vData.embed_url;
            youtubeIframe.title = vData.title;
            if (videoPlayerWrap && !videoPlayerWrap.classList.contains("d-none")) {
                youtubeIframe.src = vData.embed_url;
            }
        }
    }

    function openVideoPlayer() {
        if (!videoPlayerWrap || !youtubeIframe) return;
        if (!youtubeIframe.src && youtubeIframe.dataset.src) {
            youtubeIframe.src = youtubeIframe.dataset.src;
        }
        if (videoPreviewRow) videoPreviewRow.classList.add("d-none");
        videoPlayerWrap.classList.remove("d-none");
        videoCard.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }

    function closeVideoPlayer() {
        if (!videoPlayerWrap || !youtubeIframe) return;
        youtubeIframe.removeAttribute("src");
        videoPlayerWrap.classList.add("d-none");
        if (videoPreviewRow) videoPreviewRow.classList.remove("d-none");
    }

    [heroWatchVideoBtn, watchVideoBtn, videoThumbTrigger].filter(Boolean).forEach((btn) => {
        btn.addEventListener("click", openVideoPlayer);
    });
    if (hideVideoBtn) {
        hideVideoBtn.addEventListener("click", closeVideoPlayer);
    }
    if (ytCtrlPlay) {
        ytCtrlPlay.addEventListener("click", () => sendYtCommand("playVideo"));
    }
    if (ytCtrlPause) {
        ytCtrlPause.addEventListener("click", () => sendYtCommand("pauseVideo"));
    }
    if (ytCtrlMute) {
        ytCtrlMute.addEventListener("click", () => {
            ytMuted = !ytMuted;
            sendYtCommand(ytMuted ? "mute" : "unMute");
            if (ytCtrlMuteText) {
                ytCtrlMuteText.textContent = ytMuted ? (ui.video_unmute_btn || "Unmute") : (ui.video_mute_btn || "Mute");
            }
        });
    }

    [videoVoiceoverBtn, videoPreviewVoiceoverBtn].filter(Boolean).forEach((btn) => {
        btn.addEventListener("click", () => {
            if (activeVideoData && activeVideoData.voiceover_script && window.saathiSpeak) {
                if (youtubeIframe && videoPlayerWrap && !videoPlayerWrap.classList.contains("d-none")) {
                    sendYtCommand("mute");
                    ytMuted = true;
                    if (ytCtrlMuteText) ytCtrlMuteText.textContent = ui.video_unmute_btn || "Unmute";
                }
                window.saathiSpeak(activeVideoData.voiceover_script, null, activeVideoData.selected_language);
            }
        });
    });

    document.querySelectorAll(".video-lang-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
            const nextLang = btn.dataset.videoLang;
            if (!nextLang) return;
            document.querySelectorAll(".video-lang-btn").forEach((b) => {
                b.classList.toggle("is-active", b.dataset.videoLang === nextLang);
            });
            fetch(`/api/lesson/${encodeURIComponent(lesson.slug)}/video?lang=${encodeURIComponent(nextLang)}`)
                .then((res) => res.json())
                .then((vData) => {
                    if (vData && !vData.error) {
                        applyVideoData(vData);
                    }
                })
                .catch(() => null);
        });
    });

    if (videoFullscreenBtn && videoFrameBox) {
        videoFullscreenBtn.addEventListener("click", () => {
            const target = videoFrameBox;
            if (target.requestFullscreen) {
                target.requestFullscreen().catch(() => null);
            } else if (target.webkitRequestFullscreen) {
                target.webkitRequestFullscreen();
            }
        });
    }

    renderStep(0);
})();
