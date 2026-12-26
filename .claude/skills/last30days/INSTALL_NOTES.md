# last30days: как установлен

- Источник: https://github.com/mvanhorn/last30days-skill, версия 5.1.2, коммит d95277f2d684b4004383158cd71772e82dfd5cdb (MIT). Сам не обновляется.
- Не скопированы: `assets/`, `agents/`, служебные и тестовые скрипты, хук `Stop` из плагина.
- Изменён `SKILL.md`: из `allowed-tools` убраны `Bash` и `Write`, чтобы навык не получал их без запроса.
- В `.claude/settings.json` заданы безопасные настройки: без скачивания готового бинарника (`LAST30DAYS_ENGINE=python`), без чтения cookies браузера (`FROM_BROWSER=off`, `BROWSER_CONSENT=false`), без Keychain, без просьбы поставить звезду.
- При первом запуске выбирать «Skip for now»: «Auto setup» ставит сторонние программы через npx и brew.
