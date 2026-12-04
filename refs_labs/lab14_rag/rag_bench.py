#!/usr/bin/env python3
"""
Benchmark RAG prompt size and latency across values of k.

  python3 rag_bench.py --db dengue.db --k 1 2 3 5 --cold
"""
import argparse
import time

from ask_dengue import CHAT_URL, MODEL, SYSTEM, Index, retrieve, session

BENCH_QUESTIONS = [
    "Which painkillers should be avoided in dengue patients, and why?",
    "How is the Breteau index calculated?",
    "What are the warning signs of severe dengue?",
]


def query_slm(messages, cache_prompt: bool):
    t0 = time.perf_counter()
    r = session.post(
        CHAT_URL,
        json={
            "model": MODEL,
            "messages": messages,
            "max_tokens": 120,
            "temperature": 0.3,
            "top_p": 0.8,
            "presence_penalty": 1.5,
            "cache_prompt": cache_prompt,
        },
        timeout=600,
    )
    r.raise_for_status()
    total = time.perf_counter() - t0
    data = r.json()
    tm = data.get("timings", {})
    return tm.get("prompt_n", 0), tm.get("predicted_n", 0), tm.get("prompt_ms", 0.0) / 1000.0, total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="dengue.db")
    ap.add_argument("--k", nargs="+", type=int, default=[1, 2, 3, 5])
    ap.add_argument("--mode", choices=["vector", "hybrid"], default="vector")
    ap.add_argument("--cold", action="store_true", help="Disable llama-server prompt cache")
    args = ap.parse_args()

    index = Index(args.db)
    cache_prompt = not args.cold

    print(f"Benchmarking {len(BENCH_QUESTIONS)} questions (mode={args.mode}, cold={args.cold}):")
    print("k | Prompt tokens | Predicted tokens | First token (s) | Total (s)")
    for k in args.k:
        p_toks, g_toks, ttfts, totals = [], [], [], []
        for q in BENCH_QUESTIONS:
            hits, _, _ = retrieve(q, index, k=k, mode=args.mode)
            context = "\n\n".join(
                f"[{i}] (section {index.by_id[cid][1]}) {index.by_id[cid][3]}"
                for i, (_, cid) in enumerate(hits, 1)
            )
            messages = [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {q}"},
            ]
            pn, gn, ttft, tot = query_slm(messages, cache_prompt=cache_prompt)
            p_toks.append(pn)
            g_toks.append(gn)
            ttfts.append(ttft)
            totals.append(tot)
        n = len(BENCH_QUESTIONS)
        print(
            f"{k} | {sum(p_toks)/n:13.0f} | {sum(g_toks)/n:16.0f} | "
            f"{sum(ttfts)/n:15.1f} | {sum(totals)/n:9.1f}"
        )


if __name__ == "__main__":
    main()
