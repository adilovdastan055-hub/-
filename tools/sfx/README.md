# Библиотека звуков (CC0)

Все звуки — CC0 1.0 (общественное достояние): можно в любых роликах, в т.ч. коммерческих, без указания авторства.
Нормализованы до −3 dBFS, тишина в начале обрезана; `peak` в `library.json` — момент удара (ставится точно на `at`).

Использование в плане: `"sfx": {"extra": [{"src": "whoosh_whip", "at": 3.2, "volume": 0.4}]}`.

| Группа | Звуки | Для чего |
|---|---|---|
| whoosh | whoosh_slide, whoosh_whip, whoosh_fast, whoosh_clean, whoosh_space, whoosh_hit, whoosh_hit2, whoosh_trailer | переходы, вставки, наезды |
| text | text_pop, text_bubble, text_drop, text_drop2, text_max, text_max2, text_select, text_bong, text_pluck, text_pluck2 | появление крупных слов, бейджей, надписей |
| type | type_tick, type_tick2, type_click, type_click2 | печать букв подписей/кикеров (тихо, 0.15–0.3) |
| ui | ui_click, ui_click_short, ui_rollover, ui_switch, ui_toggle, ui_scroll, ui_open | клик курсора, переключение слов, интерфейс |
| glass | glass_1, glass_2 | появление стеклянных плиток |
| glitch | glitch_digital, glitch_tiny, glitch_corrupt, glitch_short | глитч-переходы, инверсия |
| impact | impact_punch, impact_hit, impact_sub | удар на наезд/акцент |
| chime | chime_success, chime_ping, chime_blip, chime_glock, chime_confirm | морфинг иконки, финал |

## Источники

- Kenney — Interface Sounds и UI Audio (kenney.nl), через github.com/Calinou/kenney-interface-sounds и github.com/Calinou/kenney-ui-audio. CC0.
- github.com/editin-labs/free-sound-effects-for-video — подборка CC0-звуков с freesound.org; ссылка на оригинал каждого — в поле `source` `library.json`.
