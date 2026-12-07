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

→ **Само предприятие и кнопка «Устроиться»** — на `object-info.php?id=<N>`, разобрано в [job-flow.md](job-flow.md).

Категории (`st=`): `mn` добыча, `fc` фермерство, `sh` производство/обработка, `hs` дома. Список предприятий зависит от района карты: на второй съёмке в выдаче был только `id=68`.

---

## 4b. Стабильность селекторов (две съёмки одного `map.php`, 2026-12-07)

| | съёмка A | съёмка B |
|---|---|---|
| id в DOM | 140 | 101 |
| общих id | 96 | 96 |

Общий блок охоты стабилен: `map_hunt_block_div`, `neut_monster_block`, `neut_right_block`, `hunt_but_1`, `hunt_but_2`. В съёмке B дополнительно есть **дубли с суффиксом `2`** (`neut_monster_block2`, `neut_right_block2`, `neut_show2`) — ловить надо оба варианта.

Различия по состоянию аккаунта, а не по разметке:
- `hwm_topline_resource_amount_*` есть только там, где респансер в топлайне отрендерился; `health_amount` / `mana` встречаются по-разному → читать через `id$=` суффиксы, а не один конкретный id.
- Появился новый префикс текста таймера: `_LOC_MAP_NEXT_HUNT_TEXT_MIN = 'мин.'`, `_LOC_MAP_NEXT_HUNT_TEXT_SEC = 'с.'`.
- Текст цели охоты шаблонный, не один: `Вы увидели следы, ведущие к лагерю X (N шт.) … у них там M золота` и `Вы услышали крик | X | (N шт.), обернувшись, Вы видите — они охраняют M золота. | +5 очков ГО`. Парсить по «монстр + (N шт.) + золото», не по первому шаблону.
- Пред-условие охоты в DOM: `Армия не сформирована либо не достаточна. Сформируйте войска на странице персонажа` → отдельный статус, а не ошибка селектора.

Версии ассетов меняются между съёмками (`map_functions.js?v=69.199703` идентичен, но в B добавлены `konva_map.js`, `pixiw.js`, `onmousemovep.js`, `attackmonster.js`) — чинить селекторы по `?v=`, а не по памяти.

---

## 5. Что ещё нужно снять (HAR постранично)

Порядок = порядок **внутриигрового курса обучения** на новом аккаунте (он сам выводит на все нужные страницы по одной, снимается чисто и по порядку).

1. **Экран боя / результат охоты**: `hunt_but_1` («Напасть») → что открывается → где итог награбленного (самое ценное, пока не снято).
2. `hunter_guild.php` / `ranger_guild.php` — лицензии охотников (+35% / +60%) и покупка.
3. `task_guild.php` — задания ГН: взять (`#task_button`) и сдать.
4. `leader_guild.php` — Гильдия Лидеров: сложность, серые отряды, бой (`#leader_button`).
5. **Конец смены**: что показывает `object-info.php` в час `Окончание смены:` и как выглядит пересмена.
6. `inventory.php` — артефакты, износ, ремонт.
7. **Логин** — в приватном окне (Ctrl+Shift+P), чистый вход + капча на входе, если вылезет.
8. Страница с **любой капчей**, если вылезет (в форме трудоустройства под капчу уже есть стили `.getjob_capcha` — см. job-flow.md).

В Firefox: F12 → Сеть → 🗑︎ «Сохранять журнал» + шестерёнка → «Отключить кэш» **и** «Логировать тела запросов и ответов» (иначе в HAR будут пустые тела, как в этой записи). Каждое действие — отдельный HAR.

---

## 6. Главная страница (home.php)

### Навигационные ссылки (из href)
 army.php, auction.php, castle.php, bselect.php, campaign.php, clanstat.php,
 forum.php, frames.php, gift_box_log.php, group_wars.php, home.php,
 hwm_donate_page_new.php, inventory.php, leader_guild.php, map.php,
 map.php?st=fc|hs|mn|sh, mapwars.php, object-info.php, one_to_one.php,
 pl_hunter_stat.php?id=<id>, plstats.php, plstats_hunters.php,
 plstats_merc.php, pvp_guild.php, roulette.php, sholders_stat.php,
 shop.php, skillwheel.php, sms.php, task_guild.php, tavern.php,
 tournaments.php, transfer.php, village2_event.php

### Ключевые ID элементов
- `MenuHome`, `MenuMap`, `MenuBattles`, `MenuTavern`, `MenuRoulette`, `MenuStat`, `MenuForum` — верхние кнопки навигации
- `hwm_header`, `hwm_topline_with_hint1..4` — хедер с ресурсами
- `area` — контейнер карты замка
- `area_bg`, `area_offset` — фон и смещение области замка
- `area_building_img<N>`, `area_building_div_anim<N>`, `area_hint<N>`, `area_header<N>` — здания замка (по индексу)

### Состояние в inline-JS
- `area_buildings = Array()` — массив зданий с координатами (`x1`, `x2` для view)
- `area_view_width[N]`, `area_view_height[N]` — размеры вида
- `tutor` — обучающий контейнер (`home_tutor_container`)
- `ReqSend = createXMLHttpReq()` — XHR-хелпер для асинхронных запросов

---

## 7. Кампания/обучение (campaign.php)

### Ключевые ID элементов
- `win_Loader`, `loading_element` — экран загрузки
- `win_Settings`, `fullscreen_setting`, `fullscreen_checkbox`, `hires_settings`, `hires_checkbox`, `btn_close_settings` — окно настроек
- `camp_inventory`, `camp_inventory_inside` — инвентарь кампании
- `btnNext` — кнопка «Далее» обучения
- `camp_menu`, `camp_panel_info_text_class` — меню и инфопанель

### Классы
- `ArrowTutorial`, `DlgCols`, `DlgHead`, `DlgText`, `WinCroppedBlockHeight`
- `btnNext`, `btn_disabled`, `btns`, `btns_nohover`
- `camp_center`, `camp_horiz_center`, `camp_inventory_inside_v`, `camp_inventory_v`
- `campaign_chromez`, `campaign_div`, `checkbox_checkmark`, `checkbox_container`
- `fullLog_croppedArea`, `fullscreen_button`, `info_head`, `info_row`, `info_separator_horizontal`
- `inv_amount`, `loader`, `loader_container`, `loader_window`, `portraitBorder_camp*`
- `toolbar_BottomLeft`, `toolbars`, `winDialog`, `window_camp`

### Состояние в inline-JS
- `camp_id = 1` — текущий этап кампании
- `armies = Array()` — армии кампании
- `camp_layers[camp_id]` — слои карты кампании
- `_LOC_CAMP_HTML_IN_WAR = 'В бой!'` — текст кнопки входа в бой
- `class_inv = 'inv_item_v'` — класс предмета инвентаря

---

## 8. Карта: обновлённые данные из второго снимка

### Состояние в inline-JS (критично для бота)
- `map_hunt_timer = 0` — секунды до следующей охоты (0 = готово)
- `MapHunterDelta = 0` — дельта таймера охоты
- `MAP_CSS_GOOD_JS_ANSWER_PREFIX = 'MAP_OBJS_OK'` — префикс успешного ответа сервера
- `MAP_CSS_GOOD_JS_ANSWER_DELIMITER = '!@!'` — разделитель в JS-ответе
- `_LOC_MAP_CONF_TXT1` — «Обнаружить новую охоту прямо сейчас за 0.1 бриллианта?»
- `_LOC_MAP_CONF_TXT2` — «…за 100 золота?»
- `_LOC_MAP_CANCEL = 'Отменить'`
- `TWO_WEEKS_OF_INSTANT_BY_GOLD_GOLD_PRICE = '100'`
- `PL_JS_SIGN = '48c1d1951b377404a0b5dc6c7aa149b9'` — **СЕКРЕТНЫЙ ТОКЕН аккаунта (не коммитить)**
- `PL_JS_RACE_ID = '1'` — раса игрока
- `top_line_im_server_url` — URL сервера ресурсов верхней панели

### Функции JS (точки входа для автоматизации)
- `hwm_map_send_attack_request(this, '', 0)` — отправить атаку на объект
- `hwm_map_send_hunt_cancel_request(event)` — отменить охоту
- `hwm_map_send_obj_block_request(event, cx, cy, 'mn'|'fc'|'sh'|'hs')` — заблокировать объект
- `hwm_handle_click(event, "object-info.php?id=N")` — клик по объекту карты → страница объекта
- `hwm_map_js_hunt_hide_buttons(el, bool)` — показать/скрыть кнопки охоты

### Измеренные предприятия (тип `mn` = добыча), id → тип / ресурс на складе / зарплата
|| id | Тип | Ресурс на складе | Зарплата |
||---|---|---|---|
|| 3 | Рудник | 832 299 | 166 |
|| 4 | Лесопилка | 896 988 | — |
|| 5 | Залежи серы | 0 | — |
|| 6 | Шахта самоцветов | 0 | — |
|| 7 | Пещера кристаллов | 126 | — |
|| 8 | Ферма | 12 023 353 | — |
|| 9 | Лаборатория | 53 | — |
|| 165 | Месторождение алмазов | 452 | — |

→ Само предприятие и кнопка «Устроиться» — на `object-info.php?id=<N>`, разобрано в job-flow.md.

---

## 9. Что ещё нужно снять (HAR постранично)

Порядок = порядок **внутриигрового курса обучения** на новом аккаунте (он сам выводит на все нужные страницы по одной, снимается чисто и по порядку).

1. **Экран боя / результат охоты**: `hunt_but_1` («Напасть») → что открывается → где итог награбленного (самое ценное, пока не снято).
2. `hunter_guild.php` / `ranger_guild.php` — лицензии охотников (+35% / +60%) и покупка.
3. `task_guild.php` — задания ГН: взять (`#task_button`) и сдать.
4. `leader_guild.php` — Гильдия Лидеров: сложность, серые отряды, бой (`#leader_button`).
5. **Конец смены**: что показывает `object-info.php` в час `Окончание смены:` и как выглядит пересмена.
6. `inventory.php` — артефакты, износ, ремонт.
7. **Логин** — в приватном окне (Ctrl+Shift+P), чистый вход + капча на входе, если вылезет.
8. Страница с **любой капчей**, если вылезет (в форме трудоустройства под капчу уже есть стили `.getjob_capcha` — см. job-flow.md).

В Firefox: F12 → Сеть → 🗑︎ «Сохранять журнал» + шестерёнка → «Отключить кэш» **и** «Логировать тела запросов и ответов» (иначе в HAR будут пустые тела, как в этой записи). Каждое действие — отдельный HAR.
