# Карта (`map.php`) — селекторы и состояние

Источник: HAR-архив от 2026-12-07, одна страница `https://www.heroeswm.ru/map.php` (cp1251),
сохранённый HTML: `data/raw/har-map.php.html` (не в git).
Кодировка ответов: **windows-1251**. Домен: `www.heroeswm.ru`, ассеты: `dcdn.heroeswm.ru`.

⚠️ В документ не вынесены значения куки-сессии и `PL_JS_SIGN` — они персональные и меняются.

---

## 1. Топлайн = готовый снимок состояния

Все значения лежат в элементах со **стабильными id** — парсить тривиально:

| Что | id | Пример |
|---|---|---|
| Игровое время сервера | `hwm_topline_time` | `18:39` |
| Онлайн игроков | `hwm_topline_online` | `4269` |
| Золото | `hwm_topline_resource_amount_gold` | `514` |
| Древесина | `hwm_topline_resource_amount_wood` | `0` |
| Руда | `hwm_topline_resource_amount_ore` | `0` |
| Ртуть | `hwm_topline_resource_amount_mercury` | `0` |
| Сера | `hwm_topline_resource_amount_sulphur` | `0` |
| Кристаллы | `hwm_topline_resource_amount_crystal` | `0` |
| Самоцветы | `hwm_topline_resource_amount_gem` | `0` |
| Алмазы | `hwm_topline_resource_amount_diamond` | `0` |
| HP героя | `health_amount` | `100` |
| Мана | `mana_amount` | — |

Ресурсы помечены атрибутом `data-hwm-topline-resource-amount="<вид>"` — можно выбирать массово:
`#ResourcesPanel [data-hwm-topline-resource-amount]`.

Меню (навигация): `MenuHome`, `MenuMap`, `MenuBattles`, `MenuTavern`, `MenuRoulette`, `MenuStat`, `MenuForum`, `MenuChat`.
→ Прямые URL разделов: `home.php`, `map.php`, `mapwars.php`, `tavern.php`, `roulette.php`, `plstats.php`, `forum.php`, `sms.php`.

---

## 2. Карта: секторы и кнопки гильдий

- Контейнер карты: `#show_map_container` → `#show_map` → `#jsmap`.
- **Секторы: `#sec_1` … `#sec_27`** (картинки `#sec_img_N`) — 27 секторов карты.
- Курсор/наведение: `#map_cursor`, `#map_naim`, `#map_naim1..4`.
- Кнопки-активности на карте (появляются только когда доступны, иначе `display:none`):
  - `#task_button` — задания Гильдии Наёмников (`btn_guildGuard.png`)
  - `#leader_button` — Гильдия Лидеров (`btn_leader.png`)
  - `#camp_button` — походы/кампании (`btn_campaigns.png`)
- Навигатор карты: `#map_navigator`, кнопки `#dbut0..#dbut8`.
- Координаты центра вида передаются в URL: `map.php?cx=50&cy=50&st=<тип>`.

**Признак доступности ГН/ГЛ:** `display` у `#task_button` / `#leader_button` — не `none` ⇒ есть активное действие.

---

## 3. Охота (Гильдия Охотников, PvE-цикл №1)

Блок охоты: `#map_hunt_block_div` → `#neut_show` (класс `.wbwhite.ohota_block`).

- Левая часть: `#neut_monster_block` → клик ведёт на `army_info.php?name=<монстр>` (статы монстра).
- Правая часть: `#neut_right_block` — **текст с разведданными**:
  > `Вы увидели следы, ведущие к лагерю <a href='army_info.php?name=goblin'>Гоблины</a> (<b>24 шт.</b>), несложно догадаться, у них там 100 золота.`
- Ссылка на статистику моба: `plstats_hunters.php?level=2&race=1&mid=goblin#goblin`
- Индикатор опасности — картинка с `title`: `<img src=".../i/map/nl1.gif" title="Опасность: очень низкая">`
  → читать `title` у `a[href^="plstats_hunters.php"] img`.
- Кнопки:
  - `#hunt_but_1` `hint="Напасть"` → JS `hwm_map_send_attack_request(this, '', 0)`
  - `#hunt_but_2` `hint="Пройти мимо"` → JS `hwm_map_send_hunt_cancel_request(event)`
- **Запасная не-JS ссылка атаки: `map.php?action=attack`** (плюс стрелка `#arrows_right4`).

Таймер до следующей охоты — в JS-переменной страницы, не в DOM:
```js
var map_hunt_timer = 0;      // секунд до новой охоты (0 = доступна)
var MapHunterDelta = 0;
```
Локализованные строки:
```js
_LOC_MAP_NEXT_HUNT_TEXT = 'Охота будет доступна через '   // + 'мин.' / 'с.'
_LOC_MAP_CONF_TXT1 = 'Обнаружить новую охоту прямо сейчас за 0.1 бриллианта?'
_LOC_MAP_CONF_TXT2 = 'Обнаружить новую охоту прямо сейчас за 100 золота?'
TWO_WEEKS_OF_INSTANT_BY_GOLD_GOLD_PRICE = '100'
```
⇒ **реролл охоты**: за 0.1 алмаза или 100 золота (нужен для стратегии «пропустить плохую цель»).

Формат AJAX-ответов карты:
```js
MAP_CSS_GOOD_JS_ANSWER_PREFIX = 'MAP_OBJS_OK'
MAP_CSS_GOOD_JS_ANSWER_DELIMITER = '!@!'
```
Персональные JS-параметры страницы: `PL_JS_SIGN` (токен, **секрет**), `PL_JS_RACE_ID`.

---

## 4. Работа (трудоустройство) — панель объектов

Блок: `#hwm_map_objects_and_buttons`.

**Кнопки типа объектов** (`.job_fl_btns_block` → `.job_fl_btn` c атрибутом `hint=`):

| `hint` | код типа | href |
|---|---|---|
| Добыча | `mn` | `map.php?cx=50&cy=50&st=mn` |
| Обработка | `fc` | `map.php?cx=50&cy=50&st=fc` |
| Производство | `sh` | `map.php?cx=50&cy=50&st=sh` |
| Дома | `hs` | `map.php?cx=50&cy=50&st=hs` |
| Гильдия Рейнджеров | — | `ranger_guild.php` |
| Гильдия Охотников | — | `hunter_guild.php` |

Выбранный тип помечен классом `.job_fl_btn_selected`.
Клик по кнопке = `hwm_map_send_obj_block_request(event, cx, cy, '<тип>')`, но у каждой есть **обычная ссылка** `map.php?cx=&cy=&st=` — для браузинг-бота надёжнее идти по ней.

**Таблица предприятий**: `<TABLE class="wb" width=460>`, заголовок `<TR class="map_obj_head">` с колонками **Тип | Клан | Ресурс | Зарплата**. Строки: `<tr class="map_obj_table_hover" onclick='hwm_handle_click(event, "object-info.php?id=<N>")'>`, внутри — 4 `<td>` со ссылками `object-info.php?id=<N>`.

Измеренные предприятия (тип `mn` = добыча), id → тип / ресурс / зарплата:

| id | Тип | Ресурс на складе | Зарплата |
|---|---|---|---|
| 3 | Рудник | 832 299 | 166 |
| 4 | Лесопилка | 896 988 | — |
| 5 | Залежи серы | 0 | — |
| 6 | Шахта самоцветов | 0 | — |
| 7 | Пещера кристаллов | 126 | — |
| 8 | Ферма | 12 023 353 | — |
| 9 | Лаборатория | 53 | — |
| 165 | Месторождение алмазов | 452 | — |

→ **Само предприятие и кнопка «Устроиться» находятся на `object-info.php?id=<N>`** — эта страница в HAR не попала, нужна отдельная запись.

---

## 5. Что ещё нужно снять (HAR постранично)

1. **Логин** — в приватном окне (Ctrl+Shift+P), чистый вход.
2. `object-info.php?id=<N>` — карточка предприятия + кнопка трудоустройства + что отдаёт после неё.
3. `hunter_guild.php` — гильдия охотников: лицензии, бонусы, состояние.
4. `task_guild.php` — задания ГН (взять/сдать).
5. `leader_guild.php` — Гильдия Лидеров: сложность, отряды, бой.
6. `inventory.php` — артефакты, износ, ремонт.
7. **Экран боя / результат охоты** (`map.php?action=attack` → куда редиректит и где лог).
8. Страница с **любой капчей**, если вылезет.

В Firefox: F12 → Сеть → 🗑︎ «Сохранять журнал» + шестерёнка → «Отключить кэш» **и** «Логировать тела запросов и ответов» (иначе в HAR будут пустые тела, как в этой записи). Каждое действие — отдельный HAR.
