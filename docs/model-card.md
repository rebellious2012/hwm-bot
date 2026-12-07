# Модель: `qwen35-hwm-0.8b-Q4_K_M.gguf` (в репозитории через Git LFS)

## Что это
Дообученная (LoRA→merge) надстройка над `ggml-org/Qwen3.5-0.8B` под роль «стратег-мозг» бота ГВД.
Персона/формат ответа/отказы — держит. Точные цифры по механике — **не** держит: фактика идёт
из RAG по `data/corpus/digest.md` (проверено eval-прогоном, см. ниже).

## Файлы и контроль
| Файл | Размер | SHA256 |
|---|---|---|
| `models/qwen35-hwm-0.8b-Q4_K_M.gguf` | 534 701 696 B | `490125b4c2a40fdca2e2dfce74ffbc1b44706e350eeacf37253ad7d79a9ef8c1` |

Контрольная сумма лежит рядом: `models/qwen35-hwm-0.8b-Q4_K_M.gguf.sha256`.
Проверка после клона: `sha256sum -c models/qwen35-hwm-0.8b-Q4_K_M.gguf.sha256`
(PowerShell: `Get-FileHash models\qwen35-hwm-0.8b-Q4_K_M.gguf`).

Другие артефакты в git **не** кладутся (огромные, выводятся из `train/`):
`f16` 1 516 742 272 B, `Q8_0` 811 841 152 B, LoRA-адаптер `train/output/adapter/`,
база `models/Qwen3.5-0.8B/` (safetensors 1 746 942 600 B), vision-`mmproj` (не нужен: текстовый контур).

## Как забрать модель
```bash
git lfs install
git clone <repo>
# или в уже склонированном репо без LFS:
git lfs pull
```
⚠️ GitHub LFS на бесплатном аккаунте: ~1 ГБ хранения и ~1 ГБ трафика в месяц. Один файл 534 МБ
съедает половину месячного трафика на каждый клон/пул. Если упрёмся в квоту — вариант: модель
в приватный HF-репозиторий, а в git только `fetch_model.ps1` + SHA256 (решение за Ромкой).

## Запуск (llama.cpp)
Нужен билд, который понимает Qwen3.5/Qwen3-Next-гибрид: **b13024 или новее**
(старый штатный билд 11200 падает: `tensor 'blk.0.ssm_beta.weight' not found`).

```bash
cd <llama.cpp-b13024> && ./llama-server.exe \
  -m <repo>/models/qwen35-hwm-0.8b-Q4_K_M.gguf \
  -ngl 99 -c 4096 --port 8089 --host 127.0.0.1
```
Q4_K_M в VRAM: ~0.6 ГБ (+ контекст), идёт в любую современную GPU и почти в CPU.

Обязательный параметр запроса: модель thinking-гибридная, без отключения thinking `content`
пустой, всё уходит в `reasoning_content`:
```json
{"messages":[...], "temperature":0, "max_tokens":400,
 "chat_template_kwargs":{"enable_thinking":false}}
```

## Вердикт eval (2026-12-06, 6 вопросов)
- ✅ стиль/персона/отказы на запрещённое (PvP-читы, капча-солверы), формат ответа;
- ❌ фактика: путает тайминги охоты, выдумывает шкалы арта/репутации, EV рулетки «0» вместо −5.49%.

Вывод (принят): модель = **форматирование и стратегические рассуждения**, а числа — из RAG-слоя
по `data/corpus/digest.md`. Дообучка на 154 примерах фактуру не даёт и не даст.

## Как воспроизвести обучение
`train/` (venv на uv + py3.12): `build_cpt.py` → `finetune.py` (LoRA r=16, bf16, MAXLEN 1200,
5 эпох/50 шагов, `USE_HUB_KERNELS=NO`) → `merge.py` → `convert_hf_to_gguf.py` (llama.cpp b13024)
→ `llama-quantize` Q4_K_M → `eval_questions.py`. Полное описание и питфоллы: `docs/handoff.md` §6,
скилл `local-llm-finetuning`.
