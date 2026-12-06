#!/usr/bin/env bash
# Полный экспортный цикл: merge -> GGUF f16 -> Q8_0 -> сервер -> eval
set -euo pipefail
cd /d/rabota/rust_projects/hwm-bot/train
PY=.venv/Scripts/python.exe
GG=output/gguf
mkdir -p $GG

echo "[1/5] установка gguf-py для конвертера"
uv pip install --python .venv gguf >/dev/null 2>&1 || $PY -m pip install gguf || true

echo "[2/5] merge LoRA -> HF"
USE_HUB_KERNELS=NO $PY merge.py

echo "[3/5] convert HF -> GGUF f16"
$PY llama-src/convert_hf_to_gguf.py output/merged --outfile $GG/qwen35-hwm-0.8b-f16.gguf --outtype f16

echo "[4/5] quantize Q8_0 + Q4_K_M"
cp /d/llama-server/b13024/llama-quantize.exe $GG/ 2>/dev/null || cp /d/llama-server/llama-quantize.exe $GG/ 2>/dev/null || true
if [ -f $GG/llama-quantize.exe ]; then
  $GG/llama-quantize.exe $GG/qwen35-hwm-0.8b-f16.gguf $GG/qwen35-hwm-0.8b-Q8_0.gguf Q8_0
  $GG/llama-quantize.exe $GG/qwen35-hwm-0.8b-f16.gguf $GG/qwen35-hwm-0.8b-Q4_K_M.gguf Q4_K_M
else
  echo "WARN: llama-quantize не найден"
fi

echo "[5/5] server + eval"
cd /d/llama-server/b13024
./llama-server.exe -m /d/rabota/rust_projects/hwm-bot/train/output/gguf/qwen35-hwm-0.8b-Q8_0.gguf \
  -ngl 99 -c 4096 --port 8089 --host 127.0.0.1 > /d/rabota/rust_projects/hwm-bot/train/output/server.log 2>&1 &
SRV=$!
for i in $(seq 1 40); do
  if curl -s http://127.0.0.1:8089/health >/dev/null 2>&1; then break; fi
  sleep 3
done
cd /d/rabota/rust_projects/hwm-bot/train
$PY eval_questions.py http://127.0.0.1:8089/v1/chat/completions | tee output/eval_finetuned.txt
kill $SRV 2>/dev/null || true
ls -la $GG
echo "PIPELINE_DONE"
