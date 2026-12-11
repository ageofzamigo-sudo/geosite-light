# geosite-light

Компактный `geosite.dat` (v2ray / Xray-core / sing-box / mihomo формат).

**База:** [`SpeedeMiner/Geosite-ru-light@release/geosite_RU.dat`](https://cdn.jsdelivr.net/gh/SpeedeMiner/Geosite-ru-light@release/geosite_RU.dat)
(~18 категорий: `ru`, `win-spy`, `apple`, `github`, `steam`, `twitch`, …) — берётся без изменений.

**Добавляются:** категории из `categories.txt` (сейчас — `reddit` из v2fly).

Файл автоматически пересобирается (cron каждые 6 часов, при изменении
`categories.txt`/`build.py`, вручную — Actions → build) и публикуется на
ветку `release`.

## Статические URL (не меняются при обновлении)

- Файл: <https://raw.githubusercontent.com/ageofzamigo-sudo/geosite-light/release/geosite.dat>
- Контроль: <https://raw.githubusercontent.com/ageofzamigo-sudo/geosite-light/release/geosite.dat.sha256sum>
- Провенанс: <https://raw.githubusercontent.com/ageofzamigo-sudo/geosite-light/release/BUILD_TAG>

## Текущие категории

Из базы (SpeedeMiner): `apple`, `block`, `epicgames`, `escapefromtarkov`, `faceit`,
`github`, `google-deepmind`, `google-play`, `microsoft`, `pinterest`, `riot`,
`ru`, `steam`, `telegram`, `twitch`, `twitch-ads`, `win-spy`, `youtube`

Добавленные: `reddit` (12 правил, v2fly/domain-list-community)

## Как добавить категорию

В `categories.txt` строка на категорию (push в `main` сразу запускает
пересборку):

```
# RU-списки (из релиза runetfreedom):
refilter=https://github.com/runetfreedom/russia-blocked-geosite/releases/download/{TAG}/refilter.txt
# Любая из 1561 community-категорий v2fly/domain-list-community:
discord=https://raw.githubusercontent.com/v2fly/domain-list-community/master/data/discord
```

Внимание: имя категории не должно совпадать с именем уже существующей в базе
(иначе в файле будут две записи с одним именем). Имя в файле хранится
в верхнем регистре (так работает ядро Xray/Happ: тег `geosite:reddit`
в конфиге в любом регистре преобразуется в `REDDIT` перед поиском).

## Пример в конфиге Xray

```json
"routing": {
  "rules": [
    { "domain": [ "geosite:reddit" ], "outboundTag": "direct" },
    { "domain": [ "geosite:ru" ],     "outboundTag": "block_ru" }
  ]
}
```
