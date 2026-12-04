#!/usr/bin/env python3
"""
Lab 11 (Class 21) — Talking to llama-server from Python
Classificação de risco ambiental via API OpenAI-compatível (llama-server :8081)
com validação estrita de JSON em 10 execuções consecutivas.

Uso:
  python3 qwen_json_sensor.py --mode baseline --runs 10
  python3 qwen_json_sensor.py --mode enhanced --runs 10
  python3 qwen_json_sensor.py --mode enhanced --constrained --runs 10
"""

import argparse
import json
import re
from openai import OpenAI

BASE_URL = "http://127.0.0.1:8081/v1"
MODEL_ALIAS = "qwen3.5-0.8b"

SENSOR_INPUT = "temp_c=31.4, humidity_pct=86, standing_water=true"

BASELINE_SYSTEM = (
    "You classify dengue mosquito breeding risk from sensor readings. "
    "Reply ONLY with valid JSON: {\"risk\": \"low|medium|high\", \"reason\": \"...\"}"
)

ENHANCED_SYSTEM = (
    "You are an edge sensor classifier. Output MUST be a single valid JSON object "
    "starting with { and ending with }, with keys \"risk\" (low, medium, or high) "
    "and \"reason\" (short phrase). Do NOT include markdown fences or extra text.\n\n"
    "Example 1:\n"
    "Input: temp_c=19.0, humidity_pct=42, standing_water=false\n"
    "Output: {\"risk\": \"low\", \"reason\": \"Cool, dry air with no standing water.\"}\n\n"
    "Example 2:\n"
    "Input: temp_c=27.5, humidity_pct=70, standing_water=false\n"
    "Output: {\"risk\": \"medium\", \"reason\": \"Warm humid air, though no standing water detected.\"}"
)


def strip_think(text: str) -> str:
    """Remove residual <think>...</think> tags emitted by Qwen3.5."""
    return re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()


def run_eval(mode: str, runs: int, constrained: bool, temp: float):
    client = OpenAI(base_url=BASE_URL, api_key="not-needed")
    system_prompt = BASELINE_SYSTEM if mode == "baseline" else ENHANCED_SYSTEM
    user_prompt = (
        f"Given sensor reading: {SENSOR_INPUT}. Classify dengue breeding risk."
        if mode == "baseline"
        else f"Input: {SENSOR_INPUT}\nOutput:"
    )

    passes = 0
    for idx in range(1, runs + 1):
        kwargs = {
            "model": MODEL_ALIAS,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "max_tokens": 80,
            "temperature": temp,
            "top_p": 0.8,
            "presence_penalty": 1.5,
        }
        if constrained:
            kwargs["response_format"] = {"type": "json_object"}

        resp = client.chat.completions.create(**kwargs)
        raw = strip_think(resp.choices[0].message.content or "")

        try:
            parsed = json.loads(raw)
            valid = isinstance(parsed, dict) and "risk" in parsed and "reason" in parsed
        except json.JSONDecodeError:
            parsed = None
            valid = False

        if valid:
            passes += 1
        status = "PASS" if valid else "FAIL"
        print(f"[Run {idx:02d}/{runs:02d}] {status} | raw={raw!r}")

    print(f"\nSummary ({mode}, constrained={constrained}): {passes}/{runs} valid JSON ({passes / runs * 100:.0f}%)")
    return passes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["baseline", "enhanced"], default="enhanced")
    ap.add_argument("--runs", type=int, default=10)
    ap.add_argument("--constrained", action="store_true")
    ap.add_argument("--temp", type=float, default=0.7)
    args = ap.parse_args()
    run_eval(args.mode, args.runs, args.constrained, args.temp)


if __name__ == "__main__":
    main()
