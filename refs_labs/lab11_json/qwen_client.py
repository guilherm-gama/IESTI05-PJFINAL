#!/usr/bin/env python3
"""
Class 21 — Talking to llama-server from Python
Cliente interativo/one-shot compatível com a API OpenAI servida pelo llama-server (:8081).
"""

import re
import sys
from openai import OpenAI

client = OpenAI(base_url="http://127.0.0.1:8081/v1", api_key="not-needed")
MODEL = "qwen3.5-0.8b"


def strip_think(text: str) -> str:
    """Remove tags residuais <think>...</think> emitidas pelo Qwen3.5."""
    return re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()


def ask(messages, max_tokens: int = 128, stream: bool = True) -> str:
    """Envia uma requisição Chat Completions e retorna a resposta limpa."""
    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        max_tokens=max_tokens,
        temperature=0.7,
        top_p=0.8,
        presence_penalty=1.5,
        stream=stream,
    )
    if not stream:
        return strip_think(response.choices[0].message.content or "")

    chunks = []
    for chunk in response:
        delta = chunk.choices[0].delta.content or ""
        print(delta, end="", flush=True)
        chunks.append(delta)
    print()
    return strip_think("".join(chunks))


if __name__ == "__main__":
    history = [{"role": "system", "content": "You are concise."}]

    if len(sys.argv) > 1:
        prompt = " ".join(sys.argv[1:])
        history.append({"role": "user", "content": prompt})
        ask(history)
    else:
        print("Qwen3.5-0.8B via llama-server + openai. Ctrl+C para sair.\n")
        try:
            while True:
                prompt = input("> ").strip()
                if not prompt:
                    continue
                history.append({"role": "user", "content": prompt})
                print()
                reply = ask(history)
                history.append({"role": "assistant", "content": reply})
                print()
        except (KeyboardInterrupt, EOFError):
            print("\nEncerrado.")
