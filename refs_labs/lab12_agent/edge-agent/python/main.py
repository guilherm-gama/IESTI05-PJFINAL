import json
import os
import threading
import time
from pathlib import Path
import requests
from flask import Flask, jsonify, request, render_template_string
from arduino.app_utils import App, Bridge

LLM_URL = os.environ.get("LLM_URL", "http://192.168.1.63:8080/v1/chat/completions")
MODEL_NAME = "qwen3.5-0.8b"
WORKSPACE = Path(__file__).parent / "workspace"

# --- Sandboxed Tools (Small Attack Surface) ---
def list_workspace_files() -> str:
    files = sorted([p.name for p in WORKSPACE.iterdir() if p.is_file()])
    return json.dumps({"files": files})

def read_workspace_file(filename: str) -> str:
    safe_name = os.path.basename(filename)
    target = (WORKSPACE / safe_name).resolve()
    if not str(target).startswith(str(WORKSPACE.resolve())) or not target.is_file():
        return json.dumps({"error": f"File not allowed or not found: {safe_name}"})
    return target.read_text(encoding="utf-8")[:1000]

def set_builtin_led(state: bool) -> str:
    state_bool = bool(state)
    Bridge.call("set_led", state_bool)
    return json.dumps({"status": "ok", "led_builtin": "ON" if state_bool else "OFF"})

def set_led_matrix(pattern: str) -> str:
    allowed = {"alert", "ok", "heart", "smile", "off"}
    pat = str(pattern).lower().strip()
    if pat not in allowed:
        return json.dumps({"error": f"Invalid pattern. Allowed: {sorted(allowed)}"})
    Bridge.call("set_matrix", pat)
    return json.dumps({"status": "ok", "led_matrix_pattern": pat})

TOOL_DISPATCH = {
    "list_workspace_files": lambda args: list_workspace_files(),
    "read_workspace_file": lambda args: read_workspace_file(args.get("filename", "")),
    "set_builtin_led": lambda args: set_builtin_led(args.get("state", False)),
    "set_led_matrix": lambda args: set_led_matrix(args.get("pattern", "off")),
}

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "list_workspace_files",
            "description": "List all readable files in the sandboxed workspace directory.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_workspace_file",
            "description": "Read the text contents of a specific file in the workspace directory.",
            "parameters": {
                "type": "object",
                "properties": {"filename": {"type": "string", "description": "Name of the file to read, e.g. site_status.txt"}},
                "required": ["filename"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "set_builtin_led",
            "description": "Turn the Arduino UNO Q physical built-in LED ON (true) or OFF (false).",
            "parameters": {
                "type": "object",
                "properties": {"state": {"type": "boolean", "description": "true for ON, false for OFF"}},
                "required": ["state"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "set_led_matrix",
            "description": "Display a visual icon on the Arduino UNO Q physical 8x13 LED matrix.",
            "parameters": {
                "type": "object",
                "properties": {
                    "pattern": {
                        "type": "string",
                        "enum": ["alert", "ok", "heart", "smile", "off"],
                        "description": "Pattern name to display on the LED matrix",
                    }
                },
                "required": ["pattern"],
            },
        },
    },
]

SYSTEM_PROMPT = (
    "You are an Edge AI Agent running on an Arduino UNO Q. "
    "Use the provided tools to inspect workspace files and control the physical built-in LED and LED matrix. "
    "Always follow instructions in the workspace files carefully and call the hardware tools when requested."
)

def run_agent(user_prompt: str, max_steps: int = 5):
    t0 = time.time()
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]
    trace = []
    final_answer = ""

    for step in range(1, max_steps + 1):
        resp = requests.post(
            LLM_URL,
            json={
                "model": MODEL_NAME,
                "messages": messages,
                "tools": TOOL_SCHEMAS,
                "tool_choice": "auto",
                "temperature": 0.2,
                "max_tokens": 256,
            },
            timeout=90,
        )
        resp.raise_for_status()
        msg = resp.json()["choices"][0]["message"]
        messages.append(msg)

        tool_calls = msg.get("tool_calls") or []
        if not tool_calls:
            final_answer = msg.get("content", "")
            break

        for tc in tool_calls:
            fn_name = tc["function"]["name"]
            raw_args = tc["function"].get("arguments", "{}")
            try:
                fn_args = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
            except Exception:
                fn_args = {}
            handler = TOOL_DISPATCH.get(fn_name)
            result = handler(fn_args) if handler else json.dumps({"error": f"Unknown tool: {fn_name}"})
            trace.append({"step": step, "tool": fn_name, "arguments": fn_args, "result": result})
            messages.append({"role": "tool", "tool_call_id": tc["id"], "content": result})

    return {
        "prompt": user_prompt,
        "tool_calls": trace,
        "final_answer": final_answer,
        "elapsed_sec": round(time.time() - t0, 2),
    }

# --- Flask HTTP Interface ---
web = Flask(__name__)

HTML_PAGE = """<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>Arduino UNO Q — Edge AI Agent (Class 24)</title>
<style>
  body { font-family: system-ui, sans-serif; background: #0f172a; color: #e2e8f0; max-width: 820px; margin: 32px auto; padding: 0 16px; }
  h1 { color: #38bdf8; margin-bottom: 4px; }
  .sub { color: #94a3b8; margin-bottom: 20px; font-size: 14px; }
  textarea { width: 100%; height: 80px; background: #1e293b; color: #f8fafc; border: 1px solid #334155; border-radius: 8px; padding: 10px; font-size: 15px; }
  button { margin-top: 10px; background: #2563eb; color: white; border: none; padding: 10px 20px; border-radius: 8px; font-size: 15px; cursor: pointer; }
  button:hover { background: #1d4ed8; }
  pre { background: #020617; border: 1px solid #334155; padding: 14px; border-radius: 8px; overflow-x: auto; white-space: pre-wrap; }
  .card { background: #1e293b; border-radius: 10px; padding: 16px; margin-top: 16px; }
</style>
</head>
<body>
  <h1>🤖 Arduino UNO Q — Edge AI Agent</h1>
  <div class="sub">IESTI05 • Class 24 • Guilherme Gama (2026008473) • Local Qwen3.5-0.8B + MCU Bridge RPC</div>
  <textarea id="prompt">Read site_status.txt and execute the required hardware actions on the built-in LED and LED matrix.</textarea><br>
  <button onclick="send()">Run Agent</button>
  <button style="background:#475569;margin-left:8px" onclick="resetHw()">Reset LEDs (OFF)</button>
  <div id="out" class="card" style="display:none"></div>
<script>
async function send() {
  const out = document.getElementById("out");
  out.style.display = "block";
  out.innerHTML = "⏳ Running local agent on Arduino UNO Q...";
  const r = await fetch("/ask", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({prompt: document.getElementById("prompt").value})
  });
  const data = await r.json();
  out.innerHTML = "<h3>Tool Calls (" + data.tool_calls.length + ") — " + data.elapsed_sec + "s</h3><pre>" +
    JSON.stringify(data.tool_calls, null, 2) + "</pre><h3>Final Answer</h3><pre>" + data.final_answer + "</pre>";
}
async function resetHw() {
  await fetch("/reset", {method: "POST"});
  alert("Built-in LED and LED Matrix turned OFF.");
}
</script>
</body>
</html>"""

@web.route("/")
def index():
    return render_template_string(HTML_PAGE)

@web.route("/health")
def health():
    return jsonify({"status": "ok", "model": MODEL_NAME})

@web.route("/reset", methods=["POST"])
def reset_hw():
    set_builtin_led(False)
    set_led_matrix("off")
    return jsonify({"status": "reset"})

@web.route("/ask", methods=["POST"])
def ask():
    data = request.get_json(force=True)
    prompt = data.get("prompt", "")
    if not prompt:
        return jsonify({"error": "Missing prompt"}), 400
    try:
        return jsonify(run_agent(prompt))
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def start_web():
    web.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)

threading.Thread(target=start_web, daemon=True).start()

def loop():
    time.sleep(1)

App.run(user_loop=loop)
