"""CrowdCast — a small Gradio demo that forecasts bus crowding.

Built for Homework 4: a scikit-learn model (trained in train_model.py) is
served behind a Gradio interface and deployed as a Hugging Face Space.

Run locally:  python app.py
"""

import datetime as dt

import gradio as gr
import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BUNDLE = joblib.load("model.pkl")
MODEL = BUNDLE["model"]
FEATURES = BUNDLE["features"]

ROUTES = ["R1 · Central Loop", "R2 · Riverside", "R3 · Airport Express", "R4 · University Line"]
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
WEATHER = ["Clear", "Cloudy", "Rain", "Heavy rain"]

TEAL = "#0f766e"
TEAL_LIGHT = "#14a89b"
INK = "#0b1220"
MUTED = "#64748b"


def _score(route, hour, weekday, weather, holiday, temperature):
    row = pd.DataFrame([{
        "route_id": ROUTES.index(route),
        "hour": float(hour),
        "weekday": WEEKDAYS.index(weekday),
        "weather_id": WEATHER.index(weather),
        "holiday": int(bool(holiday)),
        "temperature": float(temperature),
    }])[FEATURES]
    return float(np.clip(MODEL.predict(row)[0], 1, 99))


def _band(value):
    if value < 40:
        return "Quiet", "#0f766e", "Plenty of seats — a comfortable trip."
    if value < 65:
        return "Busy", "#b45309", "Seats go fast after the second stop; board early."
    if value < 82:
        return "Crowded", "#c2410c", "Standing room only for most of the route."
    return "Packed", "#b91c1c", "Consider the next service or a different line."


def _card(value, label, color, advice):
    return f"""
    <div class="stat">
      <div class="stat__head">
        <span class="stat__label">Predicted crowding</span>
        <span class="pill" style="background:{color}1a;color:{color};border-color:{color}44">{label}</span>
      </div>
      <div class="stat__value" style="color:{color}">{value:.0f}<small>%</small></div>
      <div class="bar"><span style="width:{value:.0f}%;background:{color}"></span></div>
      <p class="stat__advice">{advice}</p>
    </div>
    """


def _chart(route, weekday, weather, holiday, temperature, hour):
    hours = np.arange(5, 24)
    values = [_score(route, int(h), weekday, weather, holiday, temperature) for h in hours]

    fig, ax = plt.subplots(figsize=(7.4, 3.0), dpi=140)
    ax.fill_between(hours, values, color=TEAL_LIGHT, alpha=0.16, linewidth=0)
    ax.plot(hours, values, color=TEAL, linewidth=2.2, solid_capstyle="round")
    ax.scatter([hour], [_score(route, hour, weekday, weather, holiday, temperature)],
               s=46, color=INK, zorder=5, edgecolor="white", linewidth=1.4)

    ax.set_ylim(0, 100)
    ax.set_xlim(5, 23)
    ax.set_xticks(range(6, 24, 3))
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_ylabel("Crowding (%)", color=MUTED, fontsize=8.5)
    ax.set_xlabel("Hour of day", color=MUTED, fontsize=8.5)
    ax.grid(axis="y", color="#e2e8f0", linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#cbd5e1")
    ax.tick_params(colors=MUTED, labelsize=8.5, length=0)
    ax.set_title(f"Crowding curve · {route.split('·')[0].strip()} · {weekday}",
                 color=INK, fontsize=10, loc="left", fontweight="600")
    fig.tight_layout()
    return fig


def _quiet_windows(route, weekday, weather, holiday, temperature):
    rows = []
    for hour in range(5, 24):
        value = _score(route, hour, weekday, weather, holiday, temperature)
        label, _, _ = _band(value)
        rows.append({"Hour": f"{hour:02d}:00", "Crowding": round(value), "Level": label})
    table = pd.DataFrame(rows).sort_values("Crowding").head(4)
    return table.reset_index(drop=True)


def forecast(route, weekday, hour, weather, holiday, temperature):
    value = _score(route, hour, weekday, weather, holiday, temperature)
    label, color, advice = _band(value)
    return _card(value, label, color, advice), _chart(route, weekday, weather, holiday, temperature, hour), _quiet_windows(route, weekday, weather, holiday, temperature)


CSS = """
.gradio-container { max-width: 1120px !important; }
.hero { background: linear-gradient(115deg,#07332f 0%,#0b4a46 55%,#115e59 100%);
        color:#e6fffb; padding:22px 26px; border-radius:14px; margin-bottom:18px;
        box-shadow:0 18px 40px -28px rgba(4,47,44,.9); }
.hero h1 { margin:0; font-size:26px; letter-spacing:-.02em; color:#ffffff !important; }
.hero p { margin:6px 0 0; color:#9fe8dd !important; font-size:13.5px; }
.hero span.k { font-family:ui-monospace,monospace; font-size:10.5px; letter-spacing:.26em;
               text-transform:uppercase; color:#5ed3c3; display:block; margin-bottom:8px; }
.stat { border:1px solid #dbe7e6; border-radius:14px; padding:16px 18px; background:#f7fcfb; }
.stat__head { display:flex; justify-content:space-between; align-items:center; }
.stat__label { font-size:11px; letter-spacing:.16em; text-transform:uppercase; color:#0f766e; font-weight:600; }
.pill { font-size:11.5px; padding:3px 10px; border-radius:99px; border:1px solid; font-weight:600; }
.stat__value { font-size:52px; font-weight:800; letter-spacing:-.04em; line-height:1.05; margin:6px 0 4px; }
.stat__value small { font-size:18px; font-weight:600; margin-left:2px; }
.bar { height:6px; border-radius:99px; background:#e3efee; overflow:hidden; }
.bar span { display:block; height:100%; border-radius:99px; }
.stat__advice { margin:10px 0 0; font-size:13px; color:#475569; }
footer { display:none !important; }
"""

INIT_CARD, INIT_CHART, INIT_QUIET = forecast(ROUTES[0], "Fri", 8, "Cloudy", False, 28)

FORCE_LIGHT = """() => {
  const u = new URL(window.location.href);
  if (u.searchParams.get('__theme') !== 'light') {
    u.searchParams.set('__theme', 'light');
    window.location.replace(u.toString());
  }
}"""

with gr.Blocks(title="CrowdCast · Bus Crowding Forecast", theme=gr.themes.Soft(primary_hue="teal"), css=CSS, js=FORCE_LIGHT) as demo:
    gr.HTML("""
      <div class="hero">
        <span class="k">CrowdCast · transit forecasting demo</span>
        <h1>How full will the next bus be?</h1>
        <p>Gradient-boosted regression over route, hour, weekday, weather and calendar signals —
           pick a trip and read the crowding curve before you leave.</p>
      </div>
    """)

    with gr.Row():
        with gr.Column(scale=4, min_width=280):
            route = gr.Dropdown(ROUTES, value=ROUTES[0], label="Route")
            weekday = gr.Dropdown(WEEKDAYS, value="Fri", label="Day")
            hour = gr.Slider(5, 23, value=8, step=1, label="Departure hour")
            weather = gr.Dropdown(WEATHER, value="Cloudy", label="Weather")
            temperature = gr.Slider(16, 38, value=28, step=1, label="Temperature (°C)")
            holiday = gr.Checkbox(value=False, label="Public holiday")
            go = gr.Button("Forecast crowding", variant="primary")

        with gr.Column(scale=7):
            card = gr.HTML(value=INIT_CARD)
            chart = gr.Plot(value=INIT_CHART, show_label=False)
            quiet = gr.Dataframe(value=INIT_QUIET, label="Quietest hours today", interactive=False, wrap=True)

    go.click(forecast, [route, weekday, hour, weather, holiday, temperature], [card, chart, quiet])
    for control in (route, weekday, hour, weather, holiday, temperature):
        control.change(forecast, [route, weekday, hour, weather, holiday, temperature], [card, chart, quiet])

    with gr.Accordion("Model and data notes", open=False):
        gr.Markdown(
            "Trained with scikit-learn on a synthetic but transparent dataset "
            "(peak-hour Gaussians, weekend and holiday discounts, weather penalties). "
            "`train_model.py` rebuilds the data and refits the model in seconds; "
            "MAE is roughly **2 crowding points**. "
            "This is a teaching demo, not a live transit feed."
        )

if __name__ == "__main__":
    demo.launch()

