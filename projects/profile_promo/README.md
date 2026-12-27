# Промо профиля (15 с, 1080x1920, 30 fps)

1. `build_font.py Montserrat-Black.ttf`: собирает `fonts/AdilovDisplay.ttf` (производный от Montserrat, лицензия OFL).
2. `build_assets.py <сетка.jpg> <профиль.jpg>`: вырезает аватар и обложки из скриншотов в `assets/` (не коммитится).
3. `node shot.cjs`: экран телефона из `screen.html`.
4. `esbuild scene.js --bundle --minify --global-name=S --outfile=bundle.js` (нужен пакет `three`).
5. `node render.cjs <папка> auto 0 450 1`: кадры с motion blur; `audio.py`: звук. Дальше сборка через ffmpeg.
