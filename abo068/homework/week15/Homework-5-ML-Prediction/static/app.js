/* GradeCast — client-side prediction interface. */
(function () {
  "use strict";

  const form = document.getElementById("predictorForm");
  const resultCard = document.getElementById("resultCard");
  const resultTitle = document.getElementById("resultTitle");
  const resultMessage = document.getElementById("resultMessage");
  const resultError = document.getElementById("resultError");
  const scoreRing = document.getElementById("scoreRing");
  const scoreValue = document.getElementById("scoreValue");
  const bandBadge = document.getElementById("bandBadge");
  const predictButton = document.getElementById("predictButton");
  const predictButtonLabel = predictButton.querySelector(".button-label");
  const resetButton = document.getElementById("resetButton");
  const numberInputs = Array.from(document.querySelectorAll("[data-number]"));
  const rangeInputs = Array.from(document.querySelectorAll("[data-range]"));

  let debounceTimer = null;
  let scoreAnimation = null;
  let requestController = null;
  let currentScore = 0;
  let hasScore = false;

  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function fieldElements(key) {
    return {
      number: numberInputs.find((input) => input.dataset.field === key),
      range: rangeInputs.find((input) => input.dataset.field === key),
      block: document.querySelector(`[data-input-block="${key}"]`),
      error: document.querySelector(`[data-error-for="${key}"]`),
    };
  }

  function setFieldError(key, message) {
    const { block, error, number } = fieldElements(key);
    if (!block || !error || !number) return;
    block.classList.toggle("has-error", Boolean(message));
    error.textContent = message || "";
    number.setAttribute("aria-invalid", message ? "true" : "false");
  }

  function clearAllErrors() {
    numberInputs.forEach((input) => setFieldError(input.dataset.field, ""));
  }

  function validateNumberInputs() {
    let valid = true;

    numberInputs.forEach((input) => {
      const key = input.dataset.field;
      const value = input.value.trim();

      if (value === "") {
        setFieldError(key, "A value is required.");
        valid = false;
        return;
      }

      const parsed = Number(value);
      const minimum = Number(input.min);
      const maximum = Number(input.max);
      if (!Number.isFinite(parsed)) {
        setFieldError(key, "Enter a valid number.");
        valid = false;
        return;
      }

      if (parsed < minimum || parsed > maximum) {
        setFieldError(key, `Enter a value between ${minimum} and ${maximum}.`);
        valid = false;
        return;
      }

      setFieldError(key, "");
    });

    return valid;
  }

  function collectPayload() {
    const payload = {};
    numberInputs.forEach((input) => {
      payload[input.dataset.field] = Number(input.value);
    });
    return payload;
  }

  function animateScore(target) {
    if (scoreAnimation) {
      window.cancelAnimationFrame(scoreAnimation);
    }

    if (reducedMotion) {
      currentScore = target;
      scoreValue.textContent = target.toFixed(1);
      return;
    }

    const from = hasScore ? currentScore : 0;
    const startedAt = performance.now();
    const duration = 700;

    function tick(now) {
      const progress = Math.min(1, (now - startedAt) / duration);
      const eased = 1 - Math.pow(1 - progress, 3);
      const value = from + (target - from) * eased;
      scoreValue.textContent = value.toFixed(1);
      if (progress < 1) {
        scoreAnimation = window.requestAnimationFrame(tick);
      } else {
        scoreValue.textContent = target.toFixed(1);
        scoreAnimation = null;
      }
    }

    scoreAnimation = window.requestAnimationFrame(tick);
  }

  function renderPrediction(data) {
    resultCard.dataset.band = data.band.key;
    bandBadge.textContent = data.band.label;
    resultTitle.textContent = data.band.label;
    resultMessage.textContent = data.band.message;
    resultError.textContent = "";
    scoreRing.style.setProperty("--score", String(data.predicted_score));
    scoreRing.setAttribute(
      "aria-label",
      `Predicted final score: ${data.predicted_score} out of 100. ${data.band.label}.`
    );
    animateScore(data.predicted_score);
    currentScore = data.predicted_score;
    hasScore = true;
  }

  function setLoading(isLoading) {
    resultCard.classList.toggle("is-loading", isLoading);
    predictButton.disabled = isLoading;
    predictButton.setAttribute("aria-busy", isLoading ? "true" : "false");
    predictButtonLabel.textContent = isLoading ? "Calculating..." : "Predict final score";
  }

  async function predict() {
    resultError.textContent = "";

    if (!validateNumberInputs()) {
      resultError.textContent = "Please correct the highlighted fields.";
      return;
    }

    if (requestController) {
      requestController.abort();
    }
    const controller = new AbortController();
    requestController = controller;
    setLoading(true);

    try {
      const response = await fetch("/api/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(collectPayload()),
        signal: controller.signal,
      });

      const data = await response.json().catch(function () {
        return null;
      });

      if (!response.ok || !data) {
        if (data && data.fields) {
          Object.entries(data.fields).forEach(function ([key, message]) {
            setFieldError(key, message);
          });
        }
        resultError.textContent =
          (data && data.error) || "The prediction service returned an error. Please try again.";
        return;
      }

      renderPrediction(data);
    } catch (error) {
      if (error.name === "AbortError") {
        return;
      }
      resultError.textContent = "Could not reach the prediction service. Check that the container is running.";
    } finally {
      if (requestController === controller) {
        setLoading(false);
      }
    }
  }

  function schedulePrediction(delay) {
    if (debounceTimer) {
      window.clearTimeout(debounceTimer);
    }
    debounceTimer = window.setTimeout(function () {
      debounceTimer = null;
      predict();
    }, delay);
  }

  rangeInputs.forEach(function (range) {
    range.addEventListener("input", function () {
      const key = range.dataset.field;
      const { number } = fieldElements(key);
      if (number) {
        number.value = range.value;
        setFieldError(key, "");
      }
      schedulePrediction(340);
    });
  });

  numberInputs.forEach(function (number) {
    number.addEventListener("input", function () {
      const key = number.dataset.field;
      const { range } = fieldElements(key);
      const value = number.value.trim();
      const parsed = Number(value);

      if (value !== "" && Number.isFinite(parsed) && parsed >= Number(number.min) && parsed <= Number(number.max)) {
        if (range) range.value = value;
        setFieldError(key, "");
        schedulePrediction(420);
      } else {
        schedulePrediction(0);
      }
    });
  });

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    if (debounceTimer) {
      window.clearTimeout(debounceTimer);
      debounceTimer = null;
    }
    predict();
  });

  resetButton.addEventListener("click", function () {
    numberInputs.forEach(function (input) {
      input.value = input.defaultValue;
    });
    rangeInputs.forEach(function (range) {
      const key = range.dataset.field;
      const { number } = fieldElements(key);
      if (number) range.value = number.value;
    });
    clearAllErrors();
    predict();
  });

  function applyQueryParameters() {
    const params = new URLSearchParams(window.location.search);
    numberInputs.forEach(function (input) {
      const key = input.dataset.field;
      if (!params.has(key)) return;

      const candidate = params.get(key);
      if (candidate === null || candidate.trim() === "") return;
      const parsed = Number(candidate);
      const minimum = Number(input.min);
      const maximum = Number(input.max);
      if (!Number.isFinite(parsed) || parsed < minimum || parsed > maximum) return;

      input.value = candidate;
      const { range } = fieldElements(key);
      if (range) range.value = candidate;
    });
  }

  applyQueryParameters();
  predict();
})();
