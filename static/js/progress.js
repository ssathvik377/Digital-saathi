/**
 * Digital Saathi - Accessible Multilingual Chart.js Visualizations
 */
(function () {
    "use strict";

    const dataEl = document.getElementById("progress-summary-json");
    if (!dataEl || typeof Chart === "undefined") return;

    const summary = JSON.parse(dataEl.textContent);
    const ui = window.saathiGetUi ? window.saathiGetUi() : JSON.parse(document.getElementById("saathi-ui-json").textContent);
    let moduleChart = null;
    let activityChart = null;

    function getThemeColors() {
        const isHighContrast = document.body.classList.contains("theme-high-contrast");
        return {
            text: isHighContrast ? "#FFFFFF" : "#20243A",
            grid: isHighContrast ? "#555555" : "#E1E5F2",
            barBg: isHighContrast ? "#FFD700" : "#3346A8",
            lineColor: isHighContrast ? "#4ADE80" : "#369B76",
            lineFill: isHighContrast ? "rgba(74, 222, 128, 0.25)" : "rgba(54, 155, 118, 0.16)",
        };
    }

    function renderCharts() {
        const colors = getThemeColors();
        const modCanvas = document.getElementById("moduleProgressChart");
        const actCanvas = document.getElementById("weeklyActivityChart");

        if (moduleChart) moduleChart.destroy();
        if (activityChart) activityChart.destroy();

        Chart.defaults.font.family = "'Plus Jakarta Sans', 'Atkinson Hyperlegible', 'Segoe UI', sans-serif";
        Chart.defaults.font.size = 15;
        Chart.defaults.color = colors.text;

        if (modCanvas) {
            moduleChart = new Chart(modCanvas, {
                type: "bar",
                data: {
                    labels: summary.modules.map((m) => m.title),
                    datasets: [
                        {
                            label: ui.chart_completion_label || "Completion (%)",
                            data: summary.modules.map((m) => m.completion_pct),
                            backgroundColor: colors.barBg,
                            borderRadius: 8,
                            barPercentage: 0.65,
                        },
                    ],
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false },
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            max: 100,
                            ticks: { callback: (v) => v + "%" },
                            grid: { color: colors.grid },
                        },
                        x: {
                            grid: { display: false },
                        },
                    },
                },
            });
        }

        if (actCanvas) {
            activityChart = new Chart(actCanvas, {
                type: "line",
                data: {
                    labels: summary.weekly_activity.labels,
                    datasets: [
                        {
                            label: ui.chart_points_label || "Practice Points",
                            data: summary.weekly_activity.points,
                            borderColor: colors.lineColor,
                            backgroundColor: colors.lineFill,
                            borderWidth: 4,
                            pointRadius: 6,
                            fill: true,
                            tension: 0.25,
                        },
                    ],
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false },
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            suggestedMax: 50,
                            grid: { color: colors.grid },
                        },
                        x: {
                            grid: { display: false },
                        },
                    },
                },
            });
        }
    }

    renderCharts();
    window.addEventListener("saathiThemeChanged", renderCharts);
})();
