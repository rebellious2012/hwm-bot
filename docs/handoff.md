# Handoff: всё, что наработано по проекту (срез на 2026-12-07)

Документ для продолжения работы **на другом устройстве**. Читается вместе с:
`docs/architecture.md` (архитектура v0.2) · `docs/map-selectors.md` (карта) ·
`docs/job-flow.md` (трудоустройство + анти-бот-гейт) · `docs/model-card.md` (модель) ·
`agent-skill/` (скилл агента, тот же что у Софии).

---

## 1. Онбординг на новой машине (по шагам)

```bash
git lfs install
git clone https://github.com/rebellious2012/hwm-bot.git
cd hwm-bot
git lfs pull                                  # тянет модель (534 МБ, LFS)
sha256sum -c models/qwen35-hwm-0.8b-Q4_K_M.gguf.sha256
cargo check                                   # Rust-скелет (стаб, кода почти нет)
```
Скилл агента (переносится в git специально для этого): `agent-skill/hwm-bot/SKILL.md`
→ положить в `%LOCALAPPDATA%\hermes\skills\research\hwm-bot\SKILL.md` на новой машине
(подробнее: `agent-skill/README.md`).

Что на новой машине **не** переносится автоматически: `models/Qwen3.5-0.8B/` (safetensors,
1.75 ГБ), `train/output/` (адаптер + f16/Q8_0), `data/raw/` (HAR/HTML-дампы, 30+ МБ), venv.
Всё воспроизводимо: модель из git, дампы — переснять, venv — `train/` + uv, датасет — пересобрать
через `train/build_cpt.py`.

Пути в этом документе — с машины, где шла работа (`D:\rabota\rust_projects\hwm-bot`,
`D:\llama-server\b13024`). На новой машине пути свои.

---

## 2. Решения Ромки (пересматривать только с ним)

1. **Транспорт v0.2 (2026-12-07): живой браузер, а не голое HTTP.** «Мне нужно чтобы бот кликал
   в живом браузере как реальный человек». CDP/Playwright, headful, реальные клики/курсор/паузы.
2. **Только PvE.** Никакого PvP/тактиков на старте. UI — «самый простой дизайн».
3. **Суб-аккаунт для тренировки**; реальная проверка — на другом устройстве.
4. **Граница устройств (жёсткое, дословно):** «На самой игре ничего не тестировать на этом
   устройстве!!!!!!!» → *изучение* (Ромка сам ходит браузером и снимает HAR/HTML) на этом ПК
   разрешено; **любой трафик/тесты бота — только на другом устройстве**.
5. Проект — в `D:\rabota\rust_projects\hwm-bot`, Rust; репо публичный → README для сторонних
   пользователей, секреты и id аккаунта в git запрещены.
6. Strata (:8080) ни при чём: `D:\llama-server` — отдельный собственный лаунчер llama.cpp Ромки.
7. Внутриигровой **курс обучения** Ромка считает хорошим — разведку вести на новом аккаунте по
   его шагам (он последовательно выводит на все механики).

---

## 3. Транспорт и анти-бот-гейт (главный технический вывод сеанса)

Отправка трудовых действий (`POST object_do.php`) обрастает телеметрией, которую генерирует
только живой браузер на реальной странице (полный разбор в `docs/job-flow.md`):
`num` (арифметическая заглушка из HTML), `work_code_data_element` (журнал реальных
`mousemove/mousedown/mouseup/touch*` + `cur_time` от момента загрузки страницы),
`other_data` (WebGL-GPU, ядра, экран, языки, `touchPoints`, смещение клика внутри кнопки),
одноразовые `idr`/`id3`/`time_marker`, плюс CSS под капчу (`.getjob_capcha`).

Следствия в код:
- голое HTTP невозможно в принципе; Rust-ядро говорит с браузером по CDP;
- перед ответственным кликом — реальные движения курсора 5–20 с, клик со случайным смещением
  от центра;
- запуск только на «честном» железе/профиле браузера: `other_data` выдаёт GPU и железо,
  подмена = правка JS страницы = детект. **Один аккаунт = одно устройство и один профиль**;
- детект в ГВД идёт по таймингам: в плейбуках джиттер в минуты, иногда пропущенный цикл,
  не 24/7;
- капча = стоп: пауза + уведомление в Telegram + takeover, никаких solver'ов.

Проверенные различия отпечатков съёмок: HAR №1 — Firefox 160; HAR №2–4 — Firefox 161,
GTX 980, 1920×1080, `browserLang=uk` (это и есть «другое устройство»).

---

## 4. Разведка протокола: что есть и что добрать

Инвентарь снятых HAR (файлы в `Downloads`, дампы страниц в `data/raw/har18/` и
`data/raw/har-map.php.html` — вне git):

| HAR | записей | документ с телом |
|---|---|---|
| `16-39-35` | 115 | только `map.php` (53 207) |
| `17-12-02` | 115 | `map.php` 56 031, `object-info.php?id=68` 50 805 |
| `18-00-41` | 399 | + `home.php` 80 492, `map.php?st=sh` 64 413, `object-info.php?id=264` 55 784 |
| `18-00-53` | 408 | + **`POST object_do.php` → 302** и `object-info.php?id=264&got_job=…` 50 634 |

Разобрано: карта (селекторы, блок охоты, категории `st=mn|fc|sh|hs`, JS-таймеры, цены реролла
охоты, стабильность селекторов между двумя съёмками) → `docs/map-selectors.md`;
трудоустройство целиком (форма, токен-поля, анти-бот-гейт, плашка «Вы устроены на работу!»,
`Окончание смены: HH:MM`) → `docs/job-flow.md`.

**Не снято (порядок = порядок курса обучения на новом аккаунте):**
1. цикл охоты с результатом боя (`hunt_but_1` «Напасть» → бой → итог награбленного) — самое ценное;
2. `hunter_guild.php` / `ranger_guild.php` (лицензии +35%/+60%);
3. `task_guild.php` (ГН: взять/сдать);
4. `leader_guild.php` (ГЛ: сложность, серые отряды, бой);
5. конец смены / пересмена на `object-info.php`;
6. `inventory.php` (износ/ремонт);
7. логин в приватном окне (холодный старт, капча на входе);
8. сам экран курса обучения и любая капча.

Курс обучения в присланных HAR **не попал** (по `map.php`, `home.php`, `object-info` —
ноль вхождений «обучен*»/«курс»): нужен отдельный HAR.

### Как снимать HAR (Firefox) и разбирать
F12 → Сеть → «Сохранять журнал» + шестерёнка → «Отключить кэш» **и** «Логировать тела запросов
и ответов» (иначе тела пустые — на этом споткнулся HAR №1) → «Сохранить всё как HAR»,
по одному файлу на флоу.

Разбор — `tools/har_mine.py` (stdlib, без зависимостей):
```bash
python tools/har_mine.py "<file>.har" --summary          # инвентарь: запросы, тела, вердикт
python tools/har_mine.py "<file>.har" --out out/         # дампы + отчёты в out/
python tools/har_mine.py "<file>.har" --grep "object_do" # регулярка по url/телам
```
Ручной разбор полезного в HAR (проверялось на этих файлах): тела ответов в
`entry["response"]["content"]["text"]`, заголовки в `entry["response"]["headers"]` (не в content),
`charset=windows-1251`, POST-параметры в `entry["request"]["postData"]["params"]`.

---

## 5. Знания о механиках (вне модели, источник истины)

Ядро — `data/corpus/digest.md` (15 КБ): механики, EV, правила. Ключевое:
охота 40/20 мин (ночь ×2), лицензии +35%/+60% и Благословение +30% → 14/7 мин; шанс арта
`[3+ГО]%`; анти-гринд +2/+3/+5 очков; ГН: репутация 0–10, EV ~175–306 з/задание, элементы ~20%;
рулетка EV −5.49% (не трогать); ГР коэф 1.3→4.4; ГЛ серые отряды ~110к/мес.
Правила игры п.2.1/2.2: автоматика запрещена, официальных ботов не выдают (тред «Легальные боты»
2555732 — дословно). Юридически безопасный контур — только суб-аккаунт и PvE-рутина.
Источники корпуса: вики (`?action=raw` с UA вида `HWM-corpus-research/1.0`), форум (cp1251),
daily-help.ru (таблицы опыта — в JS-объекте `tbls` внутри `tables/tables.htm`, `/about/` 403).

---

## 6. Модель и обучение

Полная карточка: `docs/model-card.md` (в т.ч. SHA256 и как тянуть из LFS). Кратко:
база `Qwen3.5-0.8B` → LoRA r=16 (5 эпох, 50 шагов, bf16, MAXLEN 1200, `USE_HUB_KERNELS=NO`)
→ merge → GGUF f16 → Q8_0 / **Q4_K_M (релизный)**. Trainable 6 389 760 / 859 375 680 (0.74%),
train_loss 2.462. Dataset: 83 SFT-пары + 71 CPT-чанка (`train/dataset/`, вне git —重建 через
`train/build_cpt.py`).

Verdict eval: стиль/персона/отказы ✓, фактика ✗ → фактура только через RAG по `digest.md`.

Питфоллы (все проверены, подробности в `agent-skill/hwm-bot/SKILL.md` и `local-llm-finetuning`):
`USE_HUB_KERNELS=NO` (нет triton на Windows), свой collator с паддингом `labels=-100`,
`warmup_steps` вместо `warmup_ratio` (transformers 5.26), `convert_hf_to_gguf.py` требует пакет
`gguf` и прямые слэши в путях, `llama-quantize` брать из бинарей b13024, при eval обязателен
`chat_template_kwargs:{"enable_thinking":false}`, llama-server для Qwen3.5 — b13024+.

---

## 7. Git-состояние

Коммиты (локально): `3c4c09c` скелет → `38c7e35` README → `5d3339c` публичный README →
`734c153` README pre-alpha → `2e1efdf` селекторы карты → `5f7266e` job-flow + стабильность →
далее `docs: handoff + скилл + модель (LFS)` (см. `git log`).

**Пуш не проходит из этой сессии:** `git push` → `exit 124`, `could not read Username`,
`/dev/tty: No such device` — нет кредов и нет TTY; `gh` не установлен. Нужен PAT c областью
`repo` (или SSH-ключ), либо пуш вручную из терминала Ромки. **Модель (534 МБ) уйдёт только
через Git LFS** — до пуша убедиться, что на GitHub в репо включён LFS и хватает квоты.

Проверено: секретов в коммитах нет (`grep` по id аккаунта/кукам/токенам → пусто). `data/raw/`,
`train/output/`, `train/dataset/`, `*.session`, `.env` в `.gitignore`. В `.gitattributes` —
`*.gguf filter=lfs`.

---

## 8. Что делать дальше (план, порядок)

1. **Доснять HAR по курсу обучения** на новом аккаунте/другом устройстве (список §4, приоритет —
   цикл охоты с результатом боя).
2. **Rust: браузерный драйвер.** `Cargo.toml`/`src/main.rs` пока стаб-заглушка. Вариант CDP-клиента
   (открытый вопрос, рекомендация — `chromiumoxide`): Chromium headful + свой профиль, `Input.
   dispatchMouseEvent` для честных событий мыши, чтение DOM через `Runtime.evaluate`.
3. **Машина состояний + детерминированные плейбуки** (`работа`, `охота`) поверх драйвера;
   safety-слой (капча→пауза+TG, kill switch, лимиты) выше чекбоксов.
4. **RAG из `digest.md`** +snapshot→JSON-контракт с моделью (`temperature 0`, thinking off).
5. `docs/architecture.md` описывает v0.2; код по нему ещё не написан.

Открытые вопросы к Ромке: CDP-клиент (`chromiumoxide` vs Playwright-обвязка) и нужен ли Chromium
(у него Firefox — а CDP это Chromium); где хранить модель если LFS-квота кончится; идём ли к
Пресс-Секретарю за официальным разрешением.

---

## 9. Полезные якоря (значения-секреты намеренно опущены)

- Домен `www.heroeswm.ru`, ассеты `dcdn.heroeswm.ru`, кодировка ответов `windows-1251`.
- Ключевые страницы: `map.php`, `map.php?st=…`, `object-info.php?id=N`, `object_do.php`,
  `home.php`, `army.php`, `tavern.php`, `auction.php`, `transfer.php`, `inventory.php`,
  `hunter_guild.php`, `ranger_guild.php`, `task_guild.php`, `leader_guild.php`, `pvp_guild.php`,
  `plstats_hunters.php`.
- Куки-имена (значения не коммитить): `PHPSESSID`, `hwm_atk`, `hwm_atd`, `hwm_html_cache`,
  `hwm_reg_user_key`, `pl_id`, `pwnp`, `perm_login`, `home_cache`, `map_cache`,
  `combat_engine66zz`, `combat_fps6zz`, `inv_cat`, `inv_r`.
- Inline-JS карты: `map_hunt_timer`, `MapHunterDelta`, `MAP_CSS_GOOD_JS_ANSWER_PREFIX`,
  `_LOC_MAP_NEXT_HUNT_TEXT(_MIN/_SEC)`, `_LOC_MAP_CONF_TXT1/2`, `TWO_WEEKS_OF_INSTANT_BY_GOLD_GOLD_PRICE`,
  `PL_JS_SIGN` (**секрет**), `PL_JS_RACE_ID`.
- Прецеденты на GitHub: `zhisme/hwm_worker` (Ruby, авто-капча+охота),
  `heroeswmbot/heroeswm_telegram_bot_def`.
