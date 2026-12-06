# LoRA-дообучение Qwen3.5-0.8B на корпусе ГВД (SFT + CPT смешанно)
import json, os, sys, random
import torch
from torch.utils.data import Dataset
from transformers import AutoTokenizer, AutoModelForImageTextToText, Trainer, TrainingArguments, DataCollatorWithPadding
from peft import LoraConfig, get_peft_model

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(HERE, '..', 'models', 'Qwen3.5-0.8B')
OUT   = os.path.join(HERE, 'output', 'adapter')
MAXLEN = 1200

random.seed(42)

tok = AutoTokenizer.from_pretrained(MODEL)
if tok.pad_token is None: tok.pad_token = tok.eos_token

def tok_chat(messages):
    full = tok.apply_chat_template(messages, add_generation_prompt=False, enable_thinking=False, tokenize=False)
    prompt = tok.apply_chat_template(messages[:-1], add_generation_prompt=True, enable_thinking=False, tokenize=False)
    fi = tok(full, add_special_tokens=False)['input_ids']
    pi = tok(prompt, add_special_tokens=False)['input_ids']
    if fi[:len(pi)] != pi:
        raise SystemExit('chat template prefix mismatch')
    ids = fi + [tok.eos_token_id]
    labels = [-100]*len(pi) + fi[len(pi):] + [tok.eos_token_id]
    return ids, labels

def tok_plain(text):
    ids = tok(text, add_special_tokens=False, truncation=True, max_length=MAXLEN)['input_ids']
    return ids + [tok.eos_token_id], ids + [tok.eos_token_id]

samples = []
for line in open(os.path.join(HERE,'dataset','sft.jsonl'),encoding='utf-8'):
    m = json.loads(line)['messages']
    ids, labels = tok_chat(m)
    if len(ids) <= MAXLEN: samples.append((ids, labels))
for line in open(os.path.join(HERE,'dataset','cpt.jsonl'),encoding='utf-8'):
    o = json.loads(line)
    ids, labels = tok_plain(f"[ГВД/heroeswm.ru] {o['text']}")
    samples.append((ids, labels))
random.shuffle(samples)
print('train samples:', len(samples))

class DS(Dataset):
    def __len__(self): return len(samples)
    def __getitem__(self, i):
        ids, labels = samples[i]
        return {'input_ids': ids, 'labels': labels, 'attention_mask': [1]*len(ids)}

def collate(batch):
    L = max(len(b['input_ids']) for b in batch)
    out = {'input_ids': [], 'attention_mask': [], 'labels': []}
    for b in batch:
        n = L - len(b['input_ids'])
        out['input_ids'].append(b['input_ids'] + [tok.pad_token_id]*n)
        out['attention_mask'].append(b['attention_mask'] + [0]*n)
        out['labels'].append(b['labels'] + [-100]*n)
    return {k: torch.tensor(v) for k, v in out.items()}

base = AutoModelForImageTextToText.from_pretrained(MODEL, dtype=torch.bfloat16, device_map='cuda')
for p in base.parameters(): p.requires_grad_(False)
cfg = LoraConfig(r=16, lora_alpha=32, lora_dropout=0.0,
                 target_modules=['q_proj','k_proj','v_proj','o_proj','gate_proj','up_proj','down_proj'],
                 bias='none', task_type='CAUSAL_LM')
model = get_peft_model(base, cfg)
model.print_trainable_parameters()

args = TrainingArguments(
    output_dir=os.path.join(HERE,'output'),
    num_train_epochs=5, per_device_train_batch_size=4, gradient_accumulation_steps=4,
    learning_rate=1.5e-4, lr_scheduler_type='cosine', warmup_steps=15,
    bf16=True, logging_steps=5, save_strategy='no', optim='adamw_torch',
    report_to=[], seed=42)
tr = Trainer(model=model, args=args, train_dataset=DS(), data_collator=collate)
tr.train()
model.save_pretrained(OUT)
tok.save_pretrained(OUT)
print('adapter saved ->', OUT)
