#!/usr/bin/env python3
"""
Lab 13 (Class 23) — Agentic AI: Tools and Controlled Workspace
Demonstra um loop agêntico sobre llama-server (/v1/chat/completions com --jinja)
com superfície de ataque mínima: leitura e escrita confinadas ao diretório workspace/
e calculadora segura via AST (sem eval).
"""

import ast
import json
import operator
import sys
from pathlib import Path
import requests

CHAT_URL = "http://127.0.0.1:8081/v1/chat/completions"
MODEL = "qwen3.5-0.8b"
MAX_TURNS = 6
WORKSPACE = (Path(__file__).resolve().parent / "workspace").resolve()

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "read_workspace_file",
            "description": "Read a text file inside the local workspace directory (e.g. 'notes.txt', 'readings.txt').",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {"type": "string", "description": "Relative file name inside workspace/"}
                },
                "required": ["filename"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Evaluate an arithmetic expression, e.g. '(26.5 + 28.0 + 30.2) / 3'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "Arithmetic expression using numbers and + - * /"}
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_report",
            "description": "Write a short report file inside the local workspace directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {"type": "string", "description": "Output filename inside workspace/, e.g. 'alert_report.txt'"},
                    "content": {"type": "string", "description": "Text content to write"},
                },
                "required": ["filename", "content"],
            },
        },
    },
]

SYSTEM = (
    "You are a local edge monitoring agent. Always inspect files with read_workspace_file, "
    "use calculate for any arithmetic (never compute averages mentally), and save the final "
    "summary with write_report when requested. Keep reasoning factual and concise."
)

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}


def _safe_path(filename: str) -> Path:
    target = (WORKSPACE / filename).resolve()
    if WORKSPACE not in target.parents and target != WORKSPACE:
        raise ValueError(f"Path traversal blocked: {filename}")
    return target


def read_workspace_file(filename: str) -> str:
    try:
        p = _safe_path(filename)
        return p.read_text(encoding="utf-8")
    except Exception as exc:
        return f"error: {exc}"


def calculate(expression: str) -> str:
    def ev(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
            return OPS[type(node.op)](ev(node.operand))
        raise ValueError("unsupported expression")

    try:
        val = ev(ast.parse(expression, mode="eval").body)
        return str(round(val, 4))
    except Exception as exc:
        return f"error: {exc}"


def write_report(filename: str, content: str) -> str:
    try:
        p = _safe_path(filename)
        p.write_text(content, encoding="utf-8")
        return f"ok: wrote {len(content)} bytes to workspace/{p.name}"
    except Exception as exc:
        return f"error: {exc}"


DISPATCH = {
    "read_workspace_file": read_workspace_file,
    "calculate": calculate,
    "write_report": write_report,
}


def run_agent(task: str):
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": task},
    ]
    print(f"=== USER TASK ===\n{task}\n")
    for turn in range(MAX_TURNS):
        resp = requests.post(
            CHAT_URL,
            json={
                "model": MODEL,
                "messages": messages,
                "tools": TOOLS,
                "tool_choice": "auto",
                "max_tokens": 400,
                "temperature": 0.2,
                "top_p": 0.8,
                "presence_penalty": 1.5,
            },
            timeout=180,
        )
        resp.raise_for_status()
        data = resp.json()
        msg = data["choices"][0]["message"]
        tm = data.get("timings", {})
        print(f"[turn {turn}] prompt_tokens={tm.get('prompt_n', '?')}, generated_tokens={tm.get('predicted_n', '?')}")

        calls = msg.get("tool_calls") or []
        if not calls:
            content = (msg.get("content") or "").strip()
            print(f"[turn {turn}] final_assistant_reply:\n{content}\n")
            break

        messages.append(msg)
        for call in calls:
            fn_name = call["function"]["name"]
            raw_args = call["function"].get("arguments") or "{}"
            try:
                args = json.loads(raw_args)
                result = DISPATCH[fn_name](**args) if fn_name in DISPATCH else f"error: unknown tool {fn_name}"
            except Exception as exc:
                args = {"raw": raw_args}
                result = f"error: invalid tool call arguments ({exc})"
            print(f"  -> tool_call: {fn_name}({args})")
            print(f"  <- tool_result: {result!r}")
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": result})


if __name__ == "__main__":
    default_task = (
        "Read 'notes.txt' and 'readings.txt'. Use calculate to compute the exact average "
        "temperature across all 6 readings, verify whether the alert policy is triggered, "
        "and write a brief summary to 'alert_report.txt' using write_report."
    )
    run_agent(" ".join(sys.argv[1:]) or default_task)
