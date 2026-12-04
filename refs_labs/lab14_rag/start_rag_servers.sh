#!/usr/bin/env bash
# Start the two llama-server processes for Edge RAG in the background.
#   SLM (Qwen3.5-0.8B) on port 8081, embedding model (bge-small) on port 8082.
# Logs go to $LOG_DIR; stop both with: pkill -x llama-server
LLAMA=${LLAMA:-$HOME/llama.cpp/build/bin/llama-server}
SLM=${SLM:-$HOME/models/Qwen_Qwen3.5-0.8B-Q8_0.gguf}
EMB=${EMB:-$HOME/models/embed/bge-small-en-v1.5-q8_0.gguf}
LOG_DIR=${LOG_DIR:-./logs}
mkdir -p "$LOG_DIR"

nohup "$LLAMA" --model "$SLM" --port 8081 --host 0.0.0.0 \
  --jinja --reasoning off --reasoning-budget 0 \
  --ctx-size 4096 --threads 4 --batch-size 512 --ubatch-size 64 \
  --predict 1024 --alias qwen3.5-0.8b > "$LOG_DIR/slm.log" 2>&1 &

nohup "$LLAMA" --model "$EMB" --port 8082 --embedding \
  --ctx-size 2048 --batch-size 2048 --ubatch-size 2048 --threads 4 \
  --alias bge-small > "$LOG_DIR/embed.log" 2>&1 &

for port in 8081 8082; do
  until curl -s "http://127.0.0.1:$port/health" | grep -q ok; do sleep 1; done
  echo "port $port ready"
done
