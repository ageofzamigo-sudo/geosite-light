# geosite-light

Компактный `geosite.dat` (v2ray / Xray-core / sing-box / mihomo формат) с нужным
набором категорий. Автоматически пересобирается при выходе нового релиза
[runetfreedom/russia-blocked-geosite](https://github.com/runetfreedom/russia-blocked-geosite)
и публикуется на ветку `release`.

## Статические URL (не меняются при обновлении)

- Файл: <https://raw.githubusercontent.com/ageofzamigo-sudo/geosite-light/release/geosite.dat>
- Контроль: <https://raw.githubusercontent.com/ageofzamigo-sudo/geosite-light/release/geosite.dat.sha256sum>
- Теги upstream: <https://raw.githubusercontent.com/ageofzamigo-sudo/geosite-light/release/BUILD_TAG>
- Релизы с историей сборок: <https://github.com/ageofzamigo-sudo/geosite-light/releases>

Обновление: каждые 6 часов (cron), при изменении `categories.txt`/`build.py`,
вручную (Actions → build → Run workflow).

## Текущие категории

| Категория | Правило в конфиге |
|---|---|
| `ru-blocked` — заблокированные в РФ домены (~73 тыс.) | `geosite:ru-blocked` |
| `reddit` | `geosite:reddit` |

Полный список: разбейте файл парсером protobuf `GeoSiteList` (поле `country_code`
в каждой записи) — например скриптом `dump_cats.py`.

## Как добавить категорию

В `categories.txt` строка на категорию (`{TAG}` подставится автоматически):

```
# RU-списки (из релиза runetfreedom):
refilter=https://github.com/runetfreedom/russia-blocked-geosite/releases/download/{TAG}/refilter.txt
win-spy=https://github.com/runetfreedom/russia-blocked-geosite/releases/download/{TAG}/win-spy.txt
# Любая из 1561 community-категорий v2fly/domain-list-community:
discord=https://raw.githubusercontent.com/v2fly/domain-list-community/master/data/discord
```

Push в `main` сразу запускает пересборку.

## Пример в конфиге Xray

```json
"routing": {
  "rules": [
    { "domain": [ "geosite:reddit" ],     "outboundTag": "direct" },
    { "domain": [ "geosite:ru-blocked" ], "outboundTag": "block_ru" }
  ]
}
```
