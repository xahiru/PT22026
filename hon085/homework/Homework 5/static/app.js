const $ = id => document.getElementById(id);
const form = $("profile");
const submit = form.querySelector("[type=submit]");
const example = JSON.parse($("initial").textContent);
const sliders = [];
let revision = 0;

$("info").addEventListener("click", () => $("notes").showModal());

for (const field of form.querySelectorAll(".field")) {
  const number = field.querySelector("input[type=number]");
  const slider = field.querySelector("input[type=range]");
  function syncSlider() {
    if (number.validity.valid) slider.value = number.value;
    slider.style.setProperty("--amount", (100 * slider.value / slider.max) + "%");
  }
  slider.addEventListener("input", () => {
    number.value = slider.value;
    syncSlider();
  });
  number.addEventListener("input", syncSlider);
  syncSlider();
  sliders.push(syncSlider);
}

function drawChart(curve, hours, score) {
  // Use a 40-point vertical window with a tick every 10 points.
  const low = Math.max(0, Math.min(60, Math.floor(curve[0].score / 10) * 10 - 10));
  const x = value => 36 + value * 13;
  const y = value => 142 - (value - low) * 3.2;
  const axes = $("axes");
  axes.replaceChildren();

  function axisElement(name, attributes, label = "") {
    const element = document.createElementNS("http://www.w3.org/2000/svg", name);
    for (const [key, value] of Object.entries(attributes)) element.setAttribute(key, value);
    element.textContent = label;
    axes.append(element);
  }
  for (let tick = low; tick <= low + 40; tick += 10) {
    axisElement("line", { x1: 36, x2: 426, y1: y(tick), y2: y(tick), stroke: "#ffffff26" });
    axisElement("text", { x: 26, y: y(tick) + 4, "text-anchor": "end" }, tick);
  }
  for (const point of curve) {
    axisElement("text", { x: x(point.hours), y: 166, "text-anchor": "middle" }, point.hours);
  }
  const path = "M" + curve.map(point => x(point.hours) + " " + y(point.score)).join(" L");
  $("curve").setAttribute("d", path);
  $("area").setAttribute("d", path + " L426 142 L36 142 Z");
  $("guide").setAttribute("d", "M" + x(hours) + " " + y(score) + " V142");
  for (const circle of [$("marker"), $("highlight")]) {
    circle.setAttribute("cx", x(hours));
    circle.setAttribute("cy", y(score));
  }
  $("chart").setAttribute("aria-label", "Estimated scores by study time: " +
    curve.map(point => point.hours + " hours, " + point.score + " points").join(". "));
}

function display(result, hours, status) {
  const score = result.prediction.toFixed(1);
  $("score").textContent = score;
  $("legend").textContent = hours + (hours === 1 ? " hour" : " hours") + " per week · " + score + " points";
  $("status").textContent = status;
  drawChart(result.curve, hours, result.prediction);
}

form.addEventListener("input", () => {
  revision++;
  $("status").textContent = "Previous";
  $("error").textContent = "";
});

form.addEventListener("reset", () => {
  revision++;
  $("error").textContent = "";
  requestAnimationFrame(() => {
    sliders.forEach(sync => sync());
    display(example, Number($("hours").value), "Example");
  });
});

form.addEventListener("submit", async event => {
  event.preventDefault();
  const current = revision;
  const inputs = Object.fromEntries(new FormData(form));
  submit.disabled = true;
  $("error").textContent = "";
  try {
    const response = await fetch("/api/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(inputs),
    });
    const result = await response.json();
    if (revision !== current) return;
    if (!response.ok) {
      $("error").textContent = result.error || "Check the four values and try again.";
      return;
    }
    display(result, Number(inputs.hours), "Predicted");
    if (window.matchMedia("(max-width: 800px)").matches) {
      document.querySelector(".results").scrollIntoView({ block: "center" });
    }
  } catch {
    if (revision === current) $("error").textContent = "Unable to get a prediction. Check the server and retry.";
  } finally {
    submit.disabled = false;
  }
});

display(example, Number($("hours").value), "Example");
