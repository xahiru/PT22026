document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("predictionForm");
    const sampleButton = document.getElementById("sampleButton");
    const predictButton = document.getElementById("predictButton");

    const scoreFill = document.querySelector(".score-fill");

    if (scoreFill) {
        const score = Number(scoreFill.dataset.score);

        if (Number.isFinite(score)) {
            scoreFill.style.width =
                `${Math.max(0, Math.min(100, score))}%`;
        }
    }

    const sample = {
        study_hours: 6.5,
        attendance: 92,
        previous_score: 76,
        assignment_score: 88
    };

    sampleButton?.addEventListener("click", () => {
        Object.entries(sample).forEach(([name, value]) => {
            const field = document.getElementById(name);
            if (field) field.value = value;
        });
    });

    form?.addEventListener("submit", () => {
        if (!form.reportValidity()) return;

        predictButton.disabled = true;
        predictButton.innerHTML = "Calculating prediction...";
    });
});
