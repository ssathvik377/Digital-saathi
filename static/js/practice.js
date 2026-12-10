/**
 * Digital Saathi - Multilingual Interactive Scam Message Checker
 */
(function () {
    "use strict";

    const input = document.getElementById("scam-message-input");
    const checkBtn = document.getElementById("check-scam-btn");
    const clearBtn = document.getElementById("clear-scam-btn");
    const verdictBox = document.getElementById("scam-verdict-box");

    if (!input || !checkBtn || !verdictBox) return;

    const ui = window.saathiGetUi ? window.saathiGetUi() : JSON.parse(document.getElementById("saathi-ui-json").textContent);

    function runScamCheck(text) {
        const headers = { "Content-Type": "application/json" };
        if (window.saathiGetCsrfToken) headers["X-CSRFToken"] = window.saathiGetCsrfToken();

        fetch("/api/scam-check", {
            method: "POST",
            headers: headers,
            body: JSON.stringify({ message: text }),
        })
            .then((res) => res.json())
            .then((data) => {
                const styleMap = {
                    danger: { cls: "verdict-danger", icon: "fa-triangle-exclamation" },
                    caution: { cls: "verdict-caution", icon: "fa-circle-exclamation" },
                    safe: { cls: "verdict-safe", icon: "fa-circle-check" },
                    empty: { cls: "verdict-caution", icon: "fa-circle-info" },
                };
                const style = styleMap[data.verdict] || styleMap.caution;

                const flagsHtml = (data.flags || [])
                    .map((flag) => `<li>${flag}</li>`)
                    .join("");

                verdictBox.className = style.cls;
                verdictBox.innerHTML = `
                    <div class="d-flex flex-wrap align-items-center justify-content-between gap-2 mb-2">
                        <h3 class="mb-0"><i class="fa-solid ${style.icon} me-2"></i>${data.title}</h3>
                        <button type="button" class="a11y-btn speak-target-btn"
                                data-speak-text="${data.title}. ${data.explanation} ${data.action}">
                            <i class="fa-solid fa-volume-high"></i> ${ui.listen_btn || "Listen"}
                        </button>
                    </div>
                    <p class="mb-2 fw-bold">${data.explanation}</p>
                    <p class="mb-2"><strong>${ui.what_to_do || "What to do:"}</strong> ${data.action}</p>
                    <ul class="mb-0">${flagsHtml}</ul>
                `;
                verdictBox.classList.remove("d-none");

                if (window.saathiSpeak) {
                    window.saathiSpeak(`${data.title}. ${data.explanation}`);
                }
            });
    }

    document.querySelectorAll(".sample-msg-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
            input.value = btn.dataset.msg || "";
            runScamCheck(input.value);
        });
    });

    checkBtn.addEventListener("click", () => {
        runScamCheck(input.value);
    });

    if (clearBtn) {
        clearBtn.addEventListener("click", () => {
            input.value = "";
            verdictBox.classList.add("d-none");
            if (window.saathiStopSpeaking) window.saathiStopSpeaking();
        });
    }
})();
