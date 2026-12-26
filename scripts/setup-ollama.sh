#!/usr/bin/env bash
set -euo pipefail
MODEL="${1:-llama3.2:3b}"
if ! command -v ollama >/dev/null 2>&1; then
  echo "Install the official Ollama CLI first: https://ollama.com/download"
  exit 1
fi
if ! ollama list >/dev/null 2>&1; then
  echo "Start Ollama in another terminal: ollama serve"
  exit 1
fi
echo "Downloading $MODEL. Internet and disk space are required for this initial step."
ollama pull "$MODEL"
ollama list
echo "Start this project with OLLAMA_MODEL=$MODEL python run.py --demo"
