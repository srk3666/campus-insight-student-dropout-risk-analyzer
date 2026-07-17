// ==========================================================
// Campus Insight - Live What-If Simulator
// Debounces slider input, calls /api/predict, and updates the
// result panel live without a page reload.
// ==========================================================

document.addEventListener("DOMContentLoaded", function () {
    const sliders = document.querySelectorAll(".whatif-slider");
    const resultBox = document.getElementById("whatifResult");
    if (!sliders.length || !resultBox) return; // only run on the Prediction page

    let debounceTimer = null;

    function updateSliderLabels() {
        sliders.forEach(slider => {
            const label = document.getElementById(slider.id + "Value");
            if (label) label.textContent = slider.value;
        });
    }

    function riskAlertClass(riskLevel) {
        if (riskLevel === "High") return "alert-danger";
        if (riskLevel === "Medium") return "alert-warning";
        return "alert-success";
    }

    function riskIcon(riskLevel) {
        if (riskLevel === "High") return "bi-exclamation-triangle-fill";
        if (riskLevel === "Medium") return "bi-exclamation-circle-fill";
        return "bi-check-circle-fill";
    }

    function progressBarClass(label) {
        if (label === "High") return "bg-danger";
        if (label === "Medium") return "bg-warning";
        return "bg-success";
    }

    async function runPrediction() {
        const payload = {
            attendance: document.getElementById("whatifAttendance").value,
            marks: document.getElementById("whatifMarks").value,
            assignment_score: document.getElementById("whatifAssignment").value,
            engagement: document.getElementById("whatifEngagement").value,
        };

        try {
            const response = await fetch("/api/predict", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload),
            });
            const data = await response.json();

            if (!data.success) {
                resultBox.innerHTML = `<div class="alert alert-secondary mb-0">${data.error || "Prediction unavailable."}</div>`;
                return;
            }

            const result = data.result;

            let probabilityBars = "";
            for (const [label, pct] of Object.entries(result.all_probabilities)) {
                probabilityBars += `
                    <div class="mb-2">
                        <div class="d-flex justify-content-between small text-muted">
                            <span>${label}</span><span>${pct}%</span>
                        </div>
                        <div class="progress" style="height: 8px;">
                            <div class="progress-bar ${progressBarClass(label)}" style="width: ${pct}%;"></div>
                        </div>
                    </div>`;
            }

            resultBox.innerHTML = `
                <div class="alert ${riskAlertClass(result.risk_level)} d-flex align-items-center gap-2 mb-3">
                    <i class="bi ${riskIcon(result.risk_level)} fs-4"></i>
                    <div><strong>${result.risk_level} Risk</strong> &mdash; ${result.risk_percentage}% confidence</div>
                </div>
                ${probabilityBars}
            `;
        } catch (err) {
            resultBox.innerHTML = `<div class="alert alert-secondary mb-0">Could not reach the prediction service.</div>`;
        }
    }

    sliders.forEach(slider => {
        slider.addEventListener("input", function () {
            updateSliderLabels();
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(runPrediction, 250); // debounce so we don't spam the server
        });
    });

    // Run once on page load with the default slider values.
    updateSliderLabels();
    runPrediction();
});
