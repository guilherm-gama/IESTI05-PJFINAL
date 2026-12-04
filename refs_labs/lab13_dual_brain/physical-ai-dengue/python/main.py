import json
import os
import re
import threading
import time
import requests
from flask import Flask, jsonify, render_template_string
from arduino.app_utils import App, Bridge

LLM_URL = os.environ.get("LLM_URL", "http://192.168.1.63:8080/v1/chat/completions")
MODEL_NAME = "qwen3.5-0.8b"

state_lock = threading.Lock()
state = {
    "board_temp_c": 44.0,
    "standing_water": False,
    "risk": "low",
    "led_color": "GREEN",
    "reason": "Waiting for first evaluation...",
    "llm_latency_sec": 0.0,
    "updated_at": "",
    "eval_count": 0,
}

SYSTEM_PROMPT = (
    "You classify mosquito breeding risk on an Arduino UNO Q sensor node into low or high.\n"
    "Rules:\n"
    "- If standing_water is true -> risk MUST be \"high\"\n"
    "- If standing_water is false -> risk MUST be \"low\"\n"
    "Reply ONLY with a single JSON object with keys \"risk\" and \"reason\" (max 12 words).\n"
    "Example 1: standing_water=false, board_temp_c=44.5 -> {\"risk\": \"low\", \"reason\": \"No standing water detected; environment is safe.\"}\n"
    "Example 2: standing_water=true, board_temp_c=45.0 -> {\"risk\": \"high\", \"reason\": \"Standing water detected; immediate mosquito breeding alert!\"}"
)

def read_board_temp():
    try:
        with open("/sys/class/thermal/thermal_zone2/temp") as f:
            return round(int(f.read().strip()) / 1000.0, 1)
    except Exception:
        return 44.5

def classify_with_llm(standing_water: bool, board_temp_c: float):
    t0 = time.time()
    prompt = f"Sensor reading: standing_water={str(standing_water).lower()}, board_temp_c={board_temp_c:.1f}. Return ONLY valid JSON."
    try:
        resp = requests.post(
            LLM_URL,
            json={
                "model": MODEL_NAME,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.1,
                "max_tokens": 80,
                "response_format": {"type": "json_object"},
            },
            timeout=60,
        )
        resp.raise_for_status()
        raw = resp.json()["choices"][0]["message"]["content"].strip()
        raw = re.sub(r"<think>.*?</think>", "", raw, flags=re.S).strip()
        parsed = json.loads(raw)
        risk = str(parsed.get("risk", "low")).lower().strip()
        if risk not in {"low", "medium", "high"}:
            risk = "high" if standing_water else "low"
        reason = str(parsed.get("reason", "Classified by local Qwen3.5-0.8B."))
    except Exception as e:
        risk = "high" if standing_water else "low"
        reason = f"Fallback classification ({e})"

    return risk, reason, round(time.time() - t0, 2)

def run_evaluation(trigger: str = "auto"):
    raw = str(Bridge.call("get_sensor_data")).strip()
    standing_water = (raw == "1")
    board_temp = read_board_temp()
    risk, reason, latency = classify_with_llm(standing_water, board_temp)
    Bridge.call("set_risk_led", risk)
    led_map = {"low": "GREEN", "medium": "YELLOW", "high": "RED"}
    with state_lock:
        state["board_temp_c"] = board_temp
        state["standing_water"] = standing_water
        state["risk"] = risk
        state["led_color"] = led_map[risk]
        state["reason"] = reason
        state["llm_latency_sec"] = latency
        state["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        state["eval_count"] += 1
        state["last_trigger"] = trigger
        return dict(state)

web = Flask(__name__)

HTML = """<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>Arduino UNO Q — Physical AI Monitor (Class 26)</title>
<style>
  body { font-family: system-ui, sans-serif; background: #0f172a; color: #e2e8f0; max-width: 780px; margin: 28px auto; padding: 0 16px; }
  h1 { color: #38bdf8; margin-bottom: 4px; }
  .sub { color: #94a3b8; font-size: 14px; margin-bottom: 18px; }
  .grid { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 14px; }
  .card { background: #1e293b; border-radius: 10px; padding: 16px; border: 1px solid #334155; }
  .val { font-size: 26px; font-weight: bold; margin-top: 6px; }
  .LOW { color: #4ade80; } .MEDIUM { color: #facc15; } .HIGH { color: #f87171; }
  button { margin-top: 16px; background: #2563eb; color: white; border: none; padding: 10px 20px; border-radius: 8px; font-size: 15px; cursor: pointer; }
  pre { background: #020617; border: 1px solid #334155; padding: 12px; border-radius: 8px; margin-top: 14px; }
</style>
</head>
<body>
  <h1>🌡️ Arduino UNO Q — Physical AI (Dual-Brain)</h1>
  <div class="sub">IESTI05 • Class 26 • Guilherme Gama (2026008473) • Sensor MCU (D13) → Bridge RPC → Qwen3.5-0.8B → RGB LEDs + Matriz</div>
  <div class="grid">
    <div class="card"><div>Sensor Água (D13)</div><div class="val" id="water">--</div></div>
    <div class="card"><div>Temp. Placa (SoC)</div><div class="val" id="temp">-- °C</div></div>
    <div class="card"><div>Veredito / LED</div><div class="val" id="risk">--</div></div>
  </div>
  <div class="card" style="margin-top:14px">
    <div><b>Veredito do Modelo (Qwen3.5-0.8B local):</b></div>
    <div id="reason" style="margin-top:6px;font-size:16px">--</div>
    <div id="meta" style="margin-top:8px;color:#94a3b8;font-size:13px">--</div>
  </div>
  <button onclick="evalNow()">🔄 Avaliar Agora</button>
  <pre id="json">Carregando...</pre>
<script>
async function refresh() {
  const r = await fetch("/api/status");
  const d = await r.json();
  document.getElementById("water").textContent = d.standing_water ? "💧 DETECTADA" : "✅ SECO";
  document.getElementById("water").className = "val " + (d.standing_water ? "HIGH" : "LOW");
  document.getElementById("temp").textContent = d.board_temp_c.toFixed(1) + " °C";
  const rk = document.getElementById("risk");
  rk.textContent = d.risk.toUpperCase() + " (" + d.led_color + ")";
  rk.className = "val " + d.risk.toUpperCase();
  document.getElementById("reason").textContent = d.reason;
  document.getElementById("meta").textContent = "Latência LLM: " + d.llm_latency_sec + "s | Avaliações: " + d.eval_count + " | Atualizado: " + d.updated_at;
  document.getElementById("json").textContent = JSON.stringify(d, null, 2);
}
async function evalNow() {
  await fetch("/api/evaluate", {method: "POST"});
  await refresh();
}
refresh();
setInterval(refresh, 1500);
</script>
</body>
</html>"""

@web.route("/")
def index():
    return render_template_string(HTML)

@web.route("/api/status")
def api_status():
    with state_lock:
        return jsonify(state)

@web.route("/api/evaluate", methods=["POST"])
def api_evaluate():
    return jsonify(run_evaluation(trigger="http"))

def start_web():
    web.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)

threading.Thread(target=start_web, daemon=True).start()

last_water = None

def loop():
    global last_water
    raw = str(Bridge.call("get_sensor_data")).strip()
    water = (raw == "1")
    if last_water is None or water != last_water:
        last_water = water
        run_evaluation(trigger="sensor_change")
    time.sleep(0.5)

App.run(user_loop=loop)
