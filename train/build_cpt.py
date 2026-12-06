#!/usr/bin/env python3
# Строит cpt.jsonl (continued pretraining чанки) из data/raw + data/corpus/digest.md
import json, re, html, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'data', 'raw')
OUT = os.path.join(ROOT, 'train', 'dataset', 'cpt.jsonl')

def strip_html(s):
    s = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', s, flags=re.S|re.I)
    s = re.sub(r'<br\s*/?>|</p>|</tr>|</div>|</li>', '\n', s, flags=re.I)
    s = re.sub(r'</t[dh]>', ' | ', s, flags=re.I)
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s)
    s = re.sub(r'[ \t]+', ' ', s)
    s = re.sub(r'\n\s*\n+', '\n', s)
    return s.strip()

def strip_wiki(s):
    s = re.sub(r'\{\{[^{}]*\}\}', ' ', s)
    s = re.sub(r'\{\{[^{}]*\}\}', ' ', s)  # вложенные
    s = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]+)\]\]', r'\1', s)
    s = re.sub(r'<[^>]+>', ' ', s)
    s = re.sub(r"'''?'", '', s)
    s = re.sub(r'\n\s*\n+', '\n\n', s)
    return s.strip()

def chunks(text, src, min_len=200, max_len=1400):
    parts, buf = [], ''
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if len(buf) + len(line) + 1 > max_len:
            if len(buf) >= min_len: parts.append(buf)
            buf = line
        else:
            buf = (buf + '\n' + line).strip()
    if len(buf) >= min_len: parts.append(buf)
    return [{'type':'cpt','src':src,'text':p} for p in parts]

out = []
# 1) digest — самый качественный текст, идём по секциям
d = open(os.path.join(ROOT,'data','corpus','digest.md'),encoding='utf-8').read()
for sec in re.split(r'\n(?=## )', d):
    out += chunks(sec, 'digest')
# 2) вики
w = strip_wiki(open(os.path.join(RAW,'wiki-heroeswm.wiki'),encoding='utf-8',errors='ignore').read())
out += chunks(w, 'wiki')
# 3) справки daily-help (tables.htm — данные внутри JS-объекта tbls)
def tables_from_js(text):
    i = text.find('tbls = {')
    if i == -1: return ''
    depth, j = 0, text.find('{', i)
    k = j
    while k < len(text):
        if text[k] == '{': depth += 1
        elif text[k] == '}':
            depth -= 1
            if depth == 0: break
        k += 1
    blob = text[j:k+1]
    out_lines = []
    # каждая таблица: Name: { caption: "...", head: [...], rows: [...] }
    for m in re.finditer(r'(\w+)\s*:\s*\{\s*caption:\s*"([^"]+)"(.*?)rows:\s*(\[.*?\])\s*,?\s*\n\s*\}', blob, flags=re.S):
        name, caption, mid, rows_src = m.groups()
        heads = re.findall(r"capt:\s*'([^']+)'", mid)
        rows_norm = re.sub(r"([a-zA-Z_]\w*)\s*:", r'"\1":', rows_src)
        rows_norm = rows_norm.replace("'", '"')
        try: rows = json.loads(rows_norm)
        except Exception: rows = []
        out_lines.append(f"Таблица «{caption}». Колонки: {' | '.join(heads)}.")
        for r in rows:
            cells = []
            for c in r:
                if isinstance(c, dict):
                    cells.append(';'.join(f'{kk}={vv}' for kk,vv in c.items()) or '0')
                else: cells.append(str(c))
            out_lines.append(' | '.join(cells))
        out_lines.append('')
    return '\n'.join(out_lines)

rawt = open(os.path.join(RAW,'help-tables.htm'),encoding='utf-8-sig',errors='ignore').read()
tt = tables_from_js(rawt)
out += chunks(tt, 'help-tables')
for f,src in [('help-guild-hunter.htm','help-hunter'),('help-guild-mercenary.htm','help-mercenary')]:
    t = strip_html(open(os.path.join(RAW,f),encoding='utf-8',errors='ignore').read())
    out += chunks(t, src)
# 4) гайд «Заработок» (md)
g = open(os.path.join(RAW,'daily-zarabotok-part1.md'),encoding='utf-8',errors='ignore').read()
out += chunks(g, 'guide-zarabotok')
# дедупликация
seen, uniq = set(), []
for c in out:
    k = c['text'][:120]
    if k in seen: continue
    seen.add(k); uniq.append(c)
with open(OUT,'w',encoding='utf-8') as f:
    for c in uniq: f.write(json.dumps(c, ensure_ascii=False)+'\n')
from collections import Counter
print('cpt chunks:', len(uniq), dict(Counter(c['src'] for c in uniq)))
# валидация sft
n=0
for line in open(os.path.join(ROOT,'train','dataset','sft.jsonl'),encoding='utf-8'):
    o=json.loads(line); assert o['messages'][-1]['role']=='assistant' and len(o['messages'])>=2; n+=1
print('sft ok:', n)
