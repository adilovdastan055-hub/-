"""Привязка слов на экране к голосу. python3 align.py <история.mjs> <папка озвучки> ; читает NN.asr.json, пишет NN.words.json (старт каждого слова)"""
import sys, json, re, subprocess, difflib, os
story, d = os.path.abspath(sys.argv[1]), sys.argv[2]
say = json.loads(subprocess.run(['node', '-e', f"import('file://{story}').then(m=>console.log(JSON.stringify(m.default.shots.map(s=>s.say))))"], capture_output=True, text=True, check=True).stdout)
norm = lambda s: re.sub(r'[^а-яa-z0-9]', '', s.lower().replace('ё', 'е'))
low = []
for i, t in enumerate(say, 1):
    f = f'{d}/{i:02d}'
    if not os.path.exists(f + '.asr.json'): continue
    a = json.load(open(f + '.asr.json')); ws = [norm(w) for w in t.replace(' —', '\u00a0—').split()] if 0 else [norm(w) for w in re.split(r' +', t.replace(' —', '\u00a0—'))]
    A, at = '', []
    for w, s, e in a['words']:
        n = norm(w)
        for k in range(len(n)): A += n[k]; at.append(s + (e - s) * k / len(n))
    B = ''.join(ws); known = {}
    for m in difflib.SequenceMatcher(None, B, A, autojunk=False).get_matching_blocks():
        for k in range(m.size): known[m.a + k] = at[m.b + k]
    r = len(known) / max(1, len(B))
    if r < .7: low.append((i, round(r, 2), a['text']))
    known.setdefault(0, .05); known[len(B)] = a['dur'] - .1; ks = sorted(known); st = []; p = 0
    for w in ws:
        if p in known: v = known[p]
        else:
            l = max(k for k in ks if k < p); h = min(k for k in ks if k > p); v = known[l] + (known[h] - known[l]) * (p - l) / (h - l)
        st.append(round(max(v, st[-1] + .05 if st else 0), 3)); p += len(w)
    json.dump(st, open(f + '.words.json', 'w'))
print('готово', len(say), 'слабое совпадение:', low)
