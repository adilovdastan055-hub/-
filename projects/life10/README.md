# 10 роликов «Кем бы ты родился?»

Вертикальные 1080×1920, 30 к/с, 92–105 с. Без озвучки и без музыки, только звуковые эффекты.

- `render/` — готовые ролики
- `render_voice/` — ролики с озвучкой, `voice/` — реплики по сценам
- `voice_scripts/` — тексты для озвучки: целиком и по сценам с таймингом
- `stories/` — сценарии (сцены, персонажи, текст)
- движок: `tools/lifesim/`, звуки: `tools/lifesim/sfx/` (SFX Kit by Wyzowl, лицензия CC0)

## Как добавить озвучку
1. Озвучить каждую сцену отдельным файлом: `01.mp3`, `02.mp3`, … (номера как в `voice_scripts`), положить в папку, например `work/voice/07_inca/`.
2. Привязать субтитры к голосу: `node lifesim/asr.mjs <папка>` (из `tools/`), затем `python3 lifesim/align.py <история.mjs> <папка>`.
3. Собрать заново: длина сцен сама подстроится под голос, эффекты станут тише.

```bash
cd tools/lifesim && npm --prefix .. ci
node cli.mjs render ../../projects/life10/stories/07_inca.mjs ../../work/life10/07_inca.mp4 ../../work/voice/07_inca
python3 mix.py ../../work/life10/07_inca.mp4 ../../work/life10/07_inca.cues.json ../../projects/life10/render/07_inca.mp4
```
