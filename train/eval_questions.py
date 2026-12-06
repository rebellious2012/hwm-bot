# Оценка: те же вопросы, что и базовой модели (эталон галлюцинации — вопрос про ГВД)
import json, sys, urllib.request

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8089/v1/chat/completions'
SYS = 'Ты — эксперт по браузерной игре «Герои войны и денег» (heroeswm.ru). Отвечай кратко.'
Q = [
 'Что такое «Герои войны и денег»?',
 'Как часто появляются нейтралы у гильдии охотников и как сократить интервал?',
 'Какой шанс выпадения артефакта с охоты?',
 'Можно ли автоматизировать игру по правилам?',
 'Как репутация наёмника влияет на интервал заданий?',
 'Стоит ли играть в рулетку ради заработка?',
]
for q in Q:
    body = {'model':'m','messages':[{'role':'system','content':SYS},{'role':'user','content':q}],
            'max_tokens':220,'temperature':0.2,
            'chat_template_kwargs':{'enable_thinking':False}}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={'Content-Type':'application/json'})
    r = json.load(urllib.request.urlopen(req, timeout=120))
    m = r['choices'][0]['message']
    print('Q:', q); print('A:', (m.get('content') or m.get('reasoning_content') or '').strip()[:400]); print('---')
