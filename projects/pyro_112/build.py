"""Раскадровка ролика «Безопасный Новый год»: PDF + текст озвучки. Кадры: output/pyro_112/frames/kadr_NN.png"""
import re, base64, io, html, subprocess, pathlib
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[2]; O = R/"output/pyro_112"; W = R/"work/pyro_112"
W.mkdir(parents=True, exist_ok=True)
NAME, POST = "[ИМЯ ФАМИЛИЯ]", "[Должность, ДЧС области/города]"
ON, OFF = "Представитель в кадре", "Голос за кадром"
# сек, место, действие, кто говорит, RU, KZ, титр, промпт, тип
S = [
(4,"Двор жилого дома, ночь","Салют сработал на балконе: искры, загорается штора. Соседи смотрят вверх. Крючок первых секунд.",OFF,
 "Одна искра — и праздник превращается в беду.","Бір ұшқын — мереке қайғыға айналуы мүмкін.","ОДНА ИСКРА — И БЕДА",
 "Sparks burst sideways across the balcony, curtain fire flickers, smoke drifts up, snow falls. The two onlookers flinch and look up. Slow handheld push-in. No people on the balcony.","ИИ"),
(6,"Новогодняя площадь, массовое гуляние","Официальный представитель обращается к зрителю прямо в камеру. Появляется плашка с должностью и Ф.И.О.",ON,
 "Дорогие друзья! Новый год — время радости. Давайте встретим его безопасно.","Құрметті достар! Жаңа жыл — қуаныш мерекесі. Оны қауіпсіз қарсы алайық!","PLATE",
 "The officer speaks calmly to camera with a small hand gesture, crowd walks behind, tree lights twinkle, light snow. Static camera with a very slow push-in.","СЪЁМКА"),
(7,"Специализированный магазин пиротехники, рейд","Представитель берёт коробку, проверяет маркировку. Продавец передаёт сертификат.",OFF,
 "Покупайте пиротехнику только в специализированных магазинах. Проверяйте сертификат и срок годности.","Пиротехниканы тек мамандандырылған дүкендерден сатып алыңыз. Сертификаты мен жарамдылық мерзімін тексеріңіз.","✓ СПЕЦМАГАЗИН  ✓ СЕРТИФИКАТ  ✓ СРОК ГОДНОСТИ",
 "The officer turns the box to read its label, the saleswoman hands over the document. Slow slide from left to right.","СЪЁМКА"),
(4,"Торговый дом, разъяснительная работа","Представитель вручает памятку семье и объясняет правила. Семья слушает.",OFF,
 "Прочитайте инструкцию до запуска, а не во время.","Нұсқаулықты отшашу атпас бұрын оқып шығыңыз.","СНАЧАЛА — ИНСТРУКЦИЯ",
 "The officer hands the leaflet to the father and explains, the family nods, shoppers pass by. Gentle orbit to the right.","СЪЁМКА"),
(5,"Балкон квартиры, ночь","Мужчина собирается поджечь салют на балконе, девушка останавливает его. До поджога дело не доходит.",OFF,
 "Не запускайте фейерверки в помещениях, с балконов, крыш и из окон.","Отшашуды үй ішінде, балконнан, шатырдан және терезеден атпаңыз.","✕ ПОМЕЩЕНИЕ  ✕ БАЛКОН  ✕ КРЫША  ✕ ОКНО",
 "The woman pulls his arm back and shakes her head, he lowers the lighter and the flame goes out. The firework tube is never lit. Subtle handheld.","ИИ"),
(7,"Открытое поле за городом, ночь","Правильный запуск: батарея салюта далеко, рядом пусто. Семья смотрит с большого расстояния.",OFF,
 "Только на открытой площадке — вдали от людей, домов, машин и деревьев. В сильный ветер — откажитесь.","Тек ашық алаңда — адамдардан, үйлерден, көліктерден және ағаштардан алыс жерде. Қатты желде бас тартыңыз.","✓ ОТКРЫТАЯ ПЛОЩАДКА  ✕ СИЛЬНЫЙ ВЕТЕР",
 "The distant firework launches straight up and bursts into gold and turquoise stars, light reflects on the snow. The family stays in place and watches. Slow crane up.","ИИ"),
(4,"То же поле, салют отработал","На первом плане дымящаяся коробка. Вдалеке отец удерживает сына и показывает: «Ждём».",OFF,
 "После запуска не подходите к изделию минимум пять минут.","Отшашу аяқталған соң кемінде бес минут жақындамаңыз.","ЖДИТЕ МИНИМУМ 5 МИНУТ",
 "Thin smoke rises from the spent box, no flames. Far away the father holds the boy back and keeps his palm raised, nobody walks closer. Locked low camera.","ИИ"),
(3,"Двор, день","Отец спокойно забирает у сына петарду и объясняет почему.",OFF,
 "И не давайте пиротехнику детям.","Пиротехниканы балаларға бермеңіз.","НЕ ИГРУШКА ДЛЯ ДЕТЕЙ",
 "The father moves the unlit firecracker away into his pocket and talks softly, the boy nods. Slow push-in.","ИИ"),
(3,"Квартира, вечер","Рука вынимает вилку гирлянды из розетки, семья собирается уходить.",OFF,
 "Уходя из дома, выключайте гирлянду.","Үйден шыққанда шыршаның шамын сөндіріңіз.","УХОДИТЕ — ВЫКЛЮЧИТЕ",
 "The hand finishes pulling the plug out, the tree lights go dark, the family puts on coats in the hallway. Rack focus from the plug to the family.","ИИ"),
(6,"Новогодняя площадь, финал","Представитель с коллегами обращается к зрителю. Крупно номера 101 и 112.",ON,
 "Берегите себя и близких. При пожаре звоните сто один или сто двенадцать. С Новым годом!","Жақындарыңызды сақтаңыз! Өрт шықса — жүз бір немесе жүз он екі. Жаңа жылыңызбен!","FINAL",
 "The officer speaks to camera with his hand on his heart, two colleagues smile behind him, lights twinkle, light snow. Slow pull-out.","СЪЁМКА"),
]
syl = lambda t: len(re.findall(r"[аеёиоуыэюяәіөүұ]", t.lower()))
t = 0; T = []
for s in S: T.append((t, t+s[0])); t += s[0]
tot = t; assert tot <= 50
for i,s in enumerate(S,1): print(i, s[0], "RU %.1f KZ %.1f слог/с" % (syl(s[4])/s[0], syl(s[5])/s[0]))
print("итого", tot, "RU", sum(syl(s[4]) for s in S)/tot, "KZ", sum(syl(s[5]) for s in S)/tot)
tc = lambda a: "%d:%02d" % divmod(a, 60)
def img(i, w=560):
    m = Image.open(O/f"frames/kadr_{i:02}.png").convert("RGB"); m.thumbnail((w, 2000)); b = io.BytesIO(); m.save(b,"JPEG",quality=86)
    return "data:image/jpeg;base64,"+base64.b64encode(b.getvalue()).decode()
def over(k):
    if k=="PLATE": return f'<div class="plate"><b>{NAME}</b><span>{POST}</span></div>'
    if k=="FINAL": return '<div class="fin"><b>101 · 112</b><span>С НОВЫМ ГОДОМ!</span></div>'
    return '<div class="ttl">'+"".join(f'<i class="{ {"✓":"ok","✕":"no"}.get(p[0],"") }">{p}</i>' for p in k.split("  "))+'</div>'
def ttl(k): return {"PLATE":f"Плашка: {NAME}, {POST}","FINAL":"101 · 112 / С НОВЫМ ГОДОМ!"}.get(k,k.replace("  "," · "))
I = [img(i) for i in range(1,11)]
cards = [f'''<div class="shot"><div class="fr"><img src="{I[i]}">{over(s[6])}</div><div class="tx">
<h2><em>{i+1}</em>{tc(T[i][0])}–{tc(T[i][1])}<small>{s[0]} сек</small><u class="{'live' if s[8]=='СЪЁМКА' else ''}">{'Снять вживую' if s[8]=='СЪЁМКА' else 'Генерация'}</u></h2>
<p class="pl">{s[1]}</p><p>{s[2]}</p><p class="l">{s[3]}</p><p class="vo">{s[4]}</p><p class="l">Титр</p><p>{ttl(s[6])}</p>
<p class="l">Промпт для оживления кадра</p><p class="pr">{s[7]}</p></div></div>''' for i,s in enumerate(S)]
pages = "".join('<section>'+"".join(cards[i:i+2])+'</section>' for i in range(0,10,2))
vo = lambda k: "".join(f"<tr><td>{tc(T[i][0])}</td><td>{s[k]}</td></tr>" for i,s in enumerate(S))
H = f'''<meta charset="utf-8"><style>
@page{{size:297mm 167mm;margin:0}}*{{box-sizing:border-box;margin:0}}body{{font:12.5px/1.42 Inter;color:#14213d}}
section{{width:297mm;height:167mm;padding:12mm;page-break-after:always;display:flex;gap:9mm;overflow:hidden}}section:last-child{{page-break-after:auto}}
.col{{flex-direction:column;gap:5mm}}h1{{font-size:30px;line-height:1.15}}.strip{{display:grid;grid-template-columns:repeat(10,1fr);gap:2mm}}.strip img{{width:100%;display:block}}.strip b{{font-size:12px}}
.info{{display:grid;grid-template-columns:repeat(3,1fr);gap:9mm}}h3{{font-size:14px;margin-bottom:1.5mm;color:#c2410c}}
.shot{{flex:1;display:flex;gap:5mm;min-width:0}}.fr{{position:relative;width:79mm;height:141mm;flex:none;overflow:hidden}}.fr img{{width:100%;height:100%;object-fit:cover;display:block}}
.tx{{flex:1;min-width:0}}h2{{font-size:17px;display:flex;align-items:center;gap:2mm;flex-wrap:wrap;margin-bottom:3mm}}h2 em{{font-style:normal;background:#c2410c;color:#fff;width:8mm;height:8mm;display:grid;place-items:center;border-radius:50%}}h2 small{{font-weight:500;color:#55607a}}
h2 u{{text-decoration:none;font-size:11px;background:#e3e8f2;padding:1mm 2mm;border-radius:1mm}}h2 u.live{{background:#14213d;color:#fff}}
.pl{{font-weight:700;margin-bottom:1mm}}.l{{font-size:11px;font-weight:600;color:#c2410c;margin-top:3.5mm}}.vo{{font-size:15px;font-weight:600;line-height:1.35}}.pr{{font-size:11px;color:#3c475f}}
.ttl,.plate,.fin{{position:absolute;left:4mm;right:4mm;bottom:22mm}}.ttl{{display:flex;flex-direction:column;align-items:flex-start;gap:1mm}}.ttl i{{font-style:normal;font-weight:800;font-size:13px;color:#fff;background:#c2410c;padding:1mm 2mm}}.ttl i.ok{{background:#15803d}}.ttl i.no{{background:#b91c1c}}
.plate{{background:#14213d;color:#fff;padding:2mm 3mm;border-left:1.2mm solid #f97316}}.plate b{{display:block;font-size:14px}}.plate span{{font-size:10.5px}}
.fin{{bottom:auto;top:12mm;text-align:center;color:#fff;text-shadow:0 1px 6px #000}}.fin b{{display:block;font-size:34px;line-height:1.1}}.fin span{{font-weight:800;font-size:14px}}
table{{border-collapse:collapse;width:100%}}td{{padding:1.7mm 0;vertical-align:top;border-top:1px solid #d5dbe8;font-size:13px}}td:first-child{{width:12mm;color:#55607a}}.two{{display:grid;grid-template-columns:1fr 1fr;gap:12mm}}
</style><section class="col"><h1>Безопасный Новый год<br>Сценарий и раскадровка, {tot} секунд, 9:16</h1>
<div class="strip">{"".join(f'<div><img src="{x}"><b>{tc(T[i][0])}</b></div>' for i,x in enumerate(I))}</div>
<div class="info"><div><h3>Идея</h3><p>Сначала опасность, затем обращение представителя, короткие правила по одному на кадр и финал с номерами 101 и 112. Одна семья проходит через ролик и всё делает правильно.</p></div>
<div><h3>Официальный представитель</h3><p>В кадрах 2, 3, 4 и 10 показан вымышленный человек: он задаёт позу, свет и план. В готовом ролике здесь должен быть реальный сотрудник. Эти кадры лучше снять на телефон по раскадровке.</p></div>
<div><h3>Монтаж</h3><p>Склейки по смене мысли, титры крупно, музыка тихо под голосом. Нижние 15% кадра оставить пустыми: там интерфейс Reels и TikTok. Генерируйте клипы от 4–5 секунд и подрезайте под тайминг.</p></div></div></section>
{pages}<section class="col"><h1>Текст озвучки</h1><div class="two"><div><h3>Русский</h3><table>{vo(4)}</table></div><div><h3>Қазақша</h3><table>{vo(5)}</table></div></div></section>'''
(W/"b.html").write_text(H)
blk = lambda k,a,b: "\n\n".join(f"[{tc(T[i][0])}–{tc(T[i][1])}] {a if s[3]==ON else b}\n{s[k]}" for i,s in enumerate(S))
cl = lambda k: " ".join(s[k] for s in S)
(O/"ozvuchka.txt").write_text(f"БЕЗОПАСНЫЙ НОВЫЙ ГОД. ОЗВУЧКА, {tot} СЕКУНД\n\n=== РУССКИЙ, ПО КАДРАМ ===\n\n{blk(4,'ПРЕДСТАВИТЕЛЬ В КАДРЕ','ГОЛОС ЗА КАДРОМ')}\n\n=== РУССКИЙ, СПЛОШНЫМ ТЕКСТОМ ===\n\n{cl(4)}\n\n=== ҚАЗАҚША, КАДР БОЙЫНША ===\n\n{blk(5,'КАДРДАҒЫ ӨКІЛ','КАДР СЫРТЫНДАҒЫ ДАУЫС')}\n\n=== ҚАЗАҚША, ТҰТАС МӘТІН ===\n\n{cl(5)}\n")
js = f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://{W}/b.html');await p.pdf({{path:'{O}/raskadrovka.pdf',preferCSSPageSize:true,printBackground:true}});await b.close()}})()"
subprocess.run(["node","-e",js],check=True)
