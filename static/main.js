/* Shoe Size Prediction – JavaScript
   Handles: prediction form, result states, mobile nav, scatter chart. */

document.addEventListener("DOMContentLoaded", function () {
    // ── Mobile menu toggle ──
    var menuBtn = document.querySelector(".mobile-menu-btn");
    var navLinks = document.querySelector(".nav-links");

    if (menuBtn && navLinks) {
        menuBtn.addEventListener("click", function () {
            var expanded = menuBtn.getAttribute("aria-expanded") === "true";
            menuBtn.setAttribute("aria-expanded", String(!expanded));
            navLinks.classList.toggle("open");
        });

        // Close on Escape
        document.addEventListener("keydown", function (e) {
            if (e.key === "Escape" && navLinks.classList.contains("open")) {
                navLinks.classList.remove("open");
                menuBtn.setAttribute("aria-expanded", "false");
                menuBtn.focus();
            }
        });
    }

    // ── Prediction form ──
    var form = document.getElementById("predict-form");
    var stateIdle = document.getElementById("result-idle");
    var stateLoading = document.getElementById("result-loading");
    var stateSuccess = document.getElementById("result-success");
    var stateError = document.getElementById("result-error");
    var resultSize = document.getElementById("result-size");
    var resultDetail = document.getElementById("result-detail");
    var errorText = document.getElementById("error-text");

    function showState(state) {
        stateIdle.hidden = state !== "idle";
        stateLoading.hidden = state !== "loading";
        stateSuccess.hidden = state !== "success";
        stateError.hidden = state !== "error";
    }

    if (form) {
        form.addEventListener("submit", function (e) {
            e.preventDefault();
            var input = document.getElementById("height-input");
            var height = parseFloat(input.value);

            if (isNaN(height) || height < 100 || height > 220) {
                errorText.textContent = "Height must be between 100 and 220 cm.";
                showState("error");
                return;
            }

            showState("loading");

            fetch("/predict", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ height: height }),
            })
                .then(function (res) {
                    return res.json().then(function (data) {
                        return { ok: res.ok, data: data };
                    });
                })
                .then(function (result) {
                    if (!result.ok) {
                        errorText.textContent =
                            result.data.error || "Prediction failed. Try a different value.";
                        showState("error");
                        return;
                    }
                    resultSize.textContent = result.data.predicted_size;
                    resultDetail.textContent =
                        "For " +
                        result.data.height +
                        " cm height, raw prediction: " +
                        result.data.predicted_raw;
                    showState("success");
                })
                .catch(function () {
                    errorText.textContent =
                        "Could not reach the server. Check your connection and try again.";
                    showState("error");
                });
        });
    }

    // ── Scatter chart ──
    function initChart() {
        var dataEl = document.getElementById("chart-data");
        var paramsEl = document.getElementById("model-params");
        var canvas = document.getElementById("scatter-chart");

        if (!dataEl || !paramsEl || !canvas) return;
        if (typeof Chart === "undefined") {
            // Chart.js not loaded yet, retry
            setTimeout(initChart, 200);
            return;
        }

        var scatter = JSON.parse(dataEl.textContent);
        var params = JSON.parse(paramsEl.textContent);

        var points = scatter.heights.map(function (h, i) {
            return { x: h, y: scatter.sizes[i] };
        });

        // Regression line endpoints
        var minH = Math.min.apply(null, scatter.heights);
        var maxH = Math.max.apply(null, scatter.heights);
        var lineData = [
            { x: minH, y: params.coef * minH + params.intercept },
            { x: maxH, y: params.coef * maxH + params.intercept },
        ];

        new Chart(canvas, {
            type: "scatter",
            data: {
                datasets: [
                    {
                        label: "Observations",
                        data: points,
                        backgroundColor: "rgba(74, 68, 64, 0.5)",
                        borderColor: "rgba(74, 68, 64, 0.7)",
                        pointRadius: 4,
                        pointHoverRadius: 6,
                        order: 2,
                    },
                    {
                        label: "Regression line",
                        data: lineData,
                        type: "line",
                        borderColor: "#c0623a",
                        borderWidth: 2,
                        pointRadius: 0,
                        fill: false,
                        order: 1,
                    },
                ],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                animation: window.matchMedia("(prefers-reduced-motion: reduce)").matches
                    ? false
                    : { duration: 400 },
                plugins: {
                    legend: {
                        position: "bottom",
                        labels: {
                            font: { size: 12 },
                            color: "#4a4440",
                            padding: 16,
                        },
                    },
                },
                scales: {
                    x: {
                        title: {
                            display: true,
                            text: "Height (cm)",
                            color: "#4a4440",
                            font: { size: 13, weight: "600" },
                        },
                        ticks: { color: "#5c5650" },
                        grid: { color: "rgba(0,0,0,0.05)" },
                    },
                    y: {
                        title: {
                            display: true,
                            text: "Shoe Size (EU)",
                            color: "#4a4440",
                            font: { size: 13, weight: "600" },
                        },
                        ticks: { color: "#5c5650" },
                        grid: { color: "rgba(0,0,0,0.05)" },
                    },
                },
            },
        });
    }

    initChart();
});

