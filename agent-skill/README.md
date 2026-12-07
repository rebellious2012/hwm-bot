# agent-skill — скилл агента, переносимый вместе с проектом

Здесь лежит копия скилла, которым пользуется агент (София) в работе над этим проектом: рабочая
память о решениях, питфоллах и питчейнах. Она кладётся в репозиторий специально для того, чтобы
на другой машине агента не пришлось обучать заново.

| Файл | Что это |
|---|---|
| `hwm-bot/SKILL.md` | основной скилл проекта: решения Ромки, транспорт v0.2, анти-бот-гейт, статус разведки, модель/обучение, питфоллы |
| `web-automation-recon-SKILL.md` | общий скилл реверса сайтов по HAR (как снимать, как разбирать, что искать) |

## Установка на новой машине (Hermes на Windows)

```bash
mkdir -p "$LOCALAPPDATA/hermes/skills/research/hwm-bot"
cp agent-skill/hwm-bot/SKILL.md "$LOCALAPPDATA/hermes/skills/research/hwm-bot/SKILL.md"
mkdir -p "$LOCALAPPDATA/hermes/skills/web-automation-recon/scripts"
cp agent-skill/web-automation-recon-SKILL.md "$LOCALAPPDATA/hermes/skills/web-automation-recon/SKILL.md"
cp tools/har_mine.py "$LOCALAPPDATA/hermes/skills/web-automation-recon/scripts/har_mine.py"
```

На Linux/macOS путь к скиллам — `~/.hermes/skills/` (структура та же: `research/hwm-bot/SKILL.md`).

## Чего в репозитории нет

Персистентная память агента (профиль пользователя, путь к проекту, правила по устройствам) живёт
в памяти Hermes на конкретной машине и в git не кладётся сознательно — там контактные данные и
номера аккаунтов. Их замена: `docs/handoff.md` §2 (решения и границы) — первый файл, который
нужно дать прочитать агенту на новой машине вместе с этим скиллом.
