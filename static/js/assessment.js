/**
 * Digital Saathi - One-Question-At-A-Time Final Digital Literacy Assessment
 */
(function () {
    "use strict";

    const dataEl = document.getElementById("assessment-questions-json");
    if (!dataEl) return;

    const questions = JSON.parse(dataEl.textContent);
    const ui = window.saathiGetUi ? window.saathiGetUi() : JSON.parse(document.getElementById("saathi-ui-json").textContent);

    let currentIdx = 0;
    const answers = {};

    const card = document.getElementById("assessment-card");
    const resultCard = document.getElementById("assessment-result-card");
    const counterEl = document.getElementById("assessment-counter");
    const categoryEl = document.getElementById("assessment-category");
    const progressBar = document.getElementById("assessment-progress-bar");
    const questionTextEl = document.getElementById("assessment-question-text");
    const optionsContainer = document.getElementById("assessment-options-container");
    const errorEl = document.getElementById("assessment-error-msg");

    const listenBtn = document.getElementById("listen-question-btn");
    const prevBtn = document.getElementById("prev-q-btn");
    const nextBtn = document.getElementById("next-q-btn");
    const submitBtn = document.getElementById("submit-assessment-btn");
    const retakeBtn = document.getElementById("retake-assessment-btn");
    const resultSummary = document.getElementById("assessment-result-summary");
    const certBox = document.getElementById("assessment-cert-box");

    function renderQuestion(idx) {
        currentIdx = idx;
        const q = questions[idx];
        if (!q) return;

        if (errorEl) errorEl.classList.add("d-none");

        counterEl.textContent = (ui.question_x_of_y || "Question {current} of {total}")
            .replace("{current}", idx + 1)
            .replace("{total}", questions.length);
        categoryEl.textContent = q.category;
        progressBar.style.width = Math.round(((idx + 1) / questions.length) * 100) + "%";
        questionTextEl.textContent = `${idx + 1}. ${q.question}`;

        optionsContainer.innerHTML = "";
        q.options.forEach((optText, optIdx) => {
            const btn = document.createElement("button");
            btn.type = "button";
            btn.className = "quiz-option-btn" + (answers[q.id] === optIdx ? " selected" : "");
            btn.innerHTML = `<span class="badge rounded-pill bg-secondary px-3 py-2">${String.fromCharCode(65 + optIdx)}</span><span>${optText}</span>`;
            btn.addEventListener("click", () => {
                answers[q.id] = optIdx;
                if (errorEl) errorEl.classList.add("d-none");
                optionsContainer.querySelectorAll(".quiz-option-btn").forEach((b) => b.classList.remove("selected"));
                btn.classList.add("selected");
            });
            optionsContainer.appendChild(btn);
        });

        prevBtn.disabled = idx === 0;
        const isLast = idx === questions.length - 1;
        nextBtn.classList.toggle("d-none", isLast);
        submitBtn.classList.toggle("d-none", !isLast);
    }

    if (listenBtn) {
        listenBtn.addEventListener("click", () => {
            const q = questions[currentIdx];
            if (!q || !window.saathiSpeak) return;
            const optsSpoken = q.options.map((o, i) => `${String.fromCharCode(65 + i)}: ${o}`).join(". ");
            window.saathiSpeak(`${q.question}. ${optsSpoken}`);
        });
    }

    if (prevBtn) {
        prevBtn.addEventListener("click", () => {
            if (currentIdx > 0) renderQuestion(currentIdx - 1);
        });
    }

    if (nextBtn) {
        nextBtn.addEventListener("click", () => {
            const q = questions[currentIdx];
            if (answers[q.id] === undefined) {
                errorEl.textContent = ui.err_answer_all || "Please choose an answer first.";
                errorEl.classList.remove("d-none");
                return;
            }
            if (currentIdx < questions.length - 1) renderQuestion(currentIdx + 1);
        });
    }

    if (submitBtn) {
        submitBtn.addEventListener("click", () => {
            const q = questions[currentIdx];
            if (answers[q.id] === undefined) {
                errorEl.textContent = ui.err_answer_all || "Please choose an answer first.";
                errorEl.classList.remove("d-none");
                return;
            }

            const headers = { "Content-Type": "application/json" };
            if (window.saathiGetCsrfToken) {
                headers["X-CSRFToken"] = window.saathiGetCsrfToken();
            }

            fetch("/api/assessment/submit", {
                method: "POST",
                headers: headers,
                body: JSON.stringify({ answers: answers }),
            })
                .then((res) => res.json())
                .then((data) => {
                    card.classList.add("d-none");
                    resultCard.classList.remove("d-none");

                    resultSummary.className = data.passed ? "verdict-safe mb-4" : "verdict-caution mb-4";
                    resultSummary.innerHTML = `
                        <h3 class="mb-2">${data.score} / ${data.total} (${data.percentage}%)</h3>
                        <p class="mb-0 fw-bold">${data.message}</p>
                    `;

                    if (data.certificate && data.certificate.download_url) {
                        certBox.className = "verdict-safe mb-4";
                        certBox.innerHTML = `
                            <h3 class="mb-2"><i class="fa-solid fa-trophy me-2"></i>${ui.cert_unlocked_title}</h3>
                            <p class="mb-3">${ui.cert_unlocked_desc} (<strong>${data.certificate.certificate_id}</strong>)</p>
                            <div class="d-flex flex-wrap gap-2">
                                <a href="${data.certificate.download_url}" class="btn-saathi btn-saathi-success">
                                    <i class="fa-solid fa-file-pdf me-1"></i>${ui.download_cert_btn}
                                </a>
                                <a href="${data.certificate.verify_url}" class="btn-saathi btn-saathi-outline">
                                    <i class="fa-solid fa-qrcode me-1"></i>${ui.verify_cert_btn}
                                </a>
                            </div>
                        `;
                    } else {
                        const elig = data.eligibility || {};
                        certBox.className = "saathi-tip-box mb-4";
                        certBox.innerHTML = `
                            <p class="fw-bold mb-2">${ui.cert_locked_desc}</p>
                            <ul class="mb-0">
                                <li>${(ui.cond_all_categories || "").replace("{done}", elig.completed_categories || 0).replace("{total}", elig.total_categories || 6)}</li>
                                <li>${(ui.cond_all_lessons || "").replace("{done}", elig.completed_lessons || 0).replace("{total}", elig.total_lessons || 8)}</li>
                                <li>${(ui.cond_final_test || "").replace("{score}", data.percentage)}</li>
                            </ul>
                        `;
                    }

                    if (window.saathiSpeak) {
                        window.saathiSpeak(data.message);
                    }
                });
        });
    }

    if (retakeBtn) {
        retakeBtn.addEventListener("click", () => {
            Object.keys(answers).forEach((k) => delete answers[k]);
            resultCard.classList.add("d-none");
            card.classList.remove("d-none");
            renderQuestion(0);
        });
    }

    renderQuestion(0);
})();
