# Сливка LoRA-адаптера в базу -> HF merged, готовый к convert_hf_to_gguf
import os, torch
from transformers import AutoModelForImageTextToText, AutoTokenizer
from peft import PeftModel

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(HERE, '..', 'models', 'Qwen3.5-0.8B')
ADAPTER = os.path.join(HERE, 'output', 'adapter')
OUT = os.path.join(HERE, 'output', 'merged')

base = AutoModelForImageTextToText.from_pretrained(MODEL, dtype=torch.bfloat16)
model = PeftModel.from_pretrained(base, ADAPTER)
model = model.merge_and_unload()
model.save_pretrained(OUT, safe_serialization=True)
AutoTokenizer.from_pretrained(ADAPTER).save_pretrained(OUT)
# шаблоны/препроцессоры — копируем из базы, чтобы GGUF-конвертер видел конфиг целиком
import shutil
for f in ['chat_template.jinja','tokenizer_config.json','config.json','preprocessor_config.json']:
    src = os.path.join(MODEL, f)
    if os.path.exists(src) and not os.path.exists(os.path.join(OUT, f)):
        shutil.copy(src, OUT)
print('merged ->', OUT)
