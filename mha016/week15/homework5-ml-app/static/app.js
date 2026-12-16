/* Homework 5 - front-end logic for the Student Performance Predictor. */
(function () {
  "use strict";

  const form = document.getElementById("predict-form");
  const statusEl = document.getElementById("form-status");
  const button = document.getElementById("predict-btn");
  const resetButton = document.getElementById("reset-btn");
  const resultCard = document.getElementById("result-card");
  const scoreRing = document.getElementById("score-ring");
  const scoreValue = document.getElementById("score-value");
  const resultMessage = document.getElementById("result-message");
  const gradeBadge = document.getElementById("grade-badge");
  const gradeValue = document.getElementById("grade-value");
  const bandBadge = document.getElementById("band-badge");
  const bandValue = document.getElementById("band-value");
  const summary = document.getElementById("input-summary");
  const summaryList = document.getElementById("summary-list");
  const featureDataEl = document.getElementById("feature-data");

  if (!form || !featureDataEl) return;

  let FEATURES = [];
  try {
    FEATURES = JSON.parse(featureDataEl.textContent);
  } catch (error) {
    FEATURES = [];
  }

  const DEFAULT_MESSAGE =
    "Fill in the form and press Predict to estimate a final score.";

  function inputFor(name) {
    return document.getElementById(name);
  }

  function errorFor(name) {
    return form.querySelector('[data-error-for="' + name + '"]');
  }

  function setFieldError(name, message) {
    const field = inputFor(name);
    const error = errorFor(name);
    if (field) field.classList.toggle("invalid", Boolean(message));
    if (error) error.textContent = message || "";
  }

  function clearErrors() {
    FEATURES.forEach((feature) => setFieldError(feature.name, ""));
  }

  function validateClientSide() {
    const errors = {};
    FEATURES.forEach((feature) => {
      const field = inputFor(feature.name);
      const raw = field ? field.value.trim() : "";
      if (raw === "") {
        errors[feature.name] = "This field is required.";
        return;
      }
      const value = Number(raw);
      if (!Number.isFinite(value)) {
        errors[feature.name] = "Please enter a number.";
      } else if (value < feature.min || value > feature.max) {
        errors[feature.name] =
          "Enter a value between " + feature.min + " and " + feature.max + ".";
      }
    });
    return errors;
  }

  function collectInputs() {
    const data = {};
    FEATURES.forEach((feature) => {
      const field = inputFor(feature.name);
      data[feature.name] = field ? Number(field.value) : null;
    });
    return data;
  }

  function setStatus(message, isError) {
    if (!statusEl) return;
    statusEl.textContent = message || "";
    statusEl.classList.toggle("error", Boolean(isError));
  }

  function resetResult() {
    resultCard.setAttribute("data-level", "idle");
    scoreRing.style.setProperty("--score", "0");
    scoreValue.textContent = "--";
    resultMessage.textContent = DEFAULT_MESSAGE;
    gradeBadge.hidden = true;
    bandBadge.hidden = true;
    summary.hidden = true;
    summaryList.replaceChildren();
  }

  function renderResult(data) {
    const score = Number(data.prediction);
    const level = data.band && data.band.level ? data.band.level : "idle";

    resultCard.setAttribute("data-level", level);
    scoreRing.style.setProperty("--score", String(score));
    scoreValue.textContent = score.toFixed(1);
    resultMessage.textContent =
      "Estimated final score based on the six inputs below. Grade and support band are shown for convenience.";

    gradeBadge.hidden = false;
    gradeValue.textContent = data.grade;
    bandBadge.hidden = false;
    bandValue.textContent = data.band ? data.band.label : "";

    summaryList.replaceChildren();
    FEATURES.forEach((feature) => {
      const li = document.createElement("li");
      const label = document.createElement("span");
      label.textContent = feature.label;
      const value = document.createElement("strong");
      const submitted = data.inputs ? data.inputs[feature.name] : null;
      value.textContent =
        submitted === null || submitted === undefined
          ? "-"
          : submitted + " " + feature.unit;
      li.append(label, value);
      summaryList.append(li);
    });
    summary.hidden = false;
  }

  function showErrors(errors, generalMessage) {
    clearErrors();
    Object.keys(errors || {}).forEach((key) => setFieldError(key, errors[key]));
    setStatus(
      generalMessage || "Please fix the highlighted fields and try again.",
      true
    );
    const firstInvalid = form.querySelector(".invalid");
    if (firstInvalid) firstInvalid.focus();
  }

  FEATURES.forEach((feature) => {
    const field = inputFor(feature.name);
    if (!field) return;
    field.addEventListener("input", () => {
      if (field.classList.contains("invalid")) setFieldError(feature.name, "");
    });
  });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    clearErrors();
    setStatus("");

    const clientErrors = validateClientSide();
    if (Object.keys(clientErrors).length > 0) {
      showErrors(clientErrors);
      return;
    }

    const originalLabel = button.textContent;
    button.disabled = true;
    button.textContent = "Predicting...";

    try {
      const response = await fetch("/api/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(collectInputs()),
      });

      let data = null;
      try {
        data = await response.json();
      } catch (error) {
        data = null;
      }

      if (!response.ok) {
        if (data && data.errors) {
          showErrors(data.errors, data.error || "Validation failed.");
        } else {
          setStatus(
            (data && data.error) ||
              "The prediction service returned an error. Please try again.",
            true
          );
        }
        return;
      }

      renderResult(data);
      setStatus("Prediction generated successfully.");
    } catch (error) {
      setStatus(
        "Could not reach the prediction API. Make sure the container is running and try again.",
        true
      );
    } finally {
      button.disabled = false;
      button.textContent = originalLabel;
    }
  });

  if (resetButton) {
    resetButton.addEventListener("click", () => {
      clearErrors();
      setStatus("");
      FEATURES.forEach((feature) => {
        const field = inputFor(feature.name);
        if (field) field.value = feature.default;
      });
      resetResult();
    });
  }
})();
