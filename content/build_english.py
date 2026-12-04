"""Traseul de engleză: validează english_b1.py (+ _c2, _c3) și scrie
  server/static/english.json    — PUBLIC (telefonul): reguli, texte, întrebări, adresele ascultărilor; FĂRĂ răspunsuri
  server/english_answers.json    — doar pe server: răspunsuri, explicații, transcrieri, compuneri model, criterii
  server/audio_manifest.json     — ce ascultări trebuie generate (content/build_audio.py le face cu Piper)
Verifică: răspunsurile acceptate trec verificarea serverului, propozițiile greșite nu; fiecare parte de examen B1 apare
în ciclul de 4 misiuni; lungimi; pozițiile răspunsurilor corecte nu se repetă prea des."""
import hashlib, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'server'))
from english_b1 import MISSIONS as M1
from english_b1_c2 import MISSIONS2
from english_b1_c3 import MISSIONS3
MISSIONS = M1 + MISSIONS2 + MISSIONS3
from english_reference import TENSES, IRREGULAR, SPEAK_HELP
import server as S   # check_part (aceeași verificare ca pe server)

VOICES = {'D': 'en_GB-northern_english_male-medium', 'A': 'en_GB-cori-high', 'B': 'en_GB-jenny_dioco-medium',
          'C': 'en_GB-alan-medium', 'E': 'en_US-lessac-high', 'F': 'en_US-ryan-high'}
TTS = {'length_scale': 1.08, 'sentence_silence': 0.35, 'turn_gap': 0.6}
EXAM = ['R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'L1', 'L2', 'L3', 'L4', 'W1', 'W2']
SPEAK_PARTS = ['Partea 1', 'Partea 2', 'Partea 3', 'Partea 4']
words = lambda h: len(re.findall(r"[A-Za-z']+", re.sub(r'<[^>]+>', ' ', h)))
errs, manifest = [], {}

def clip(spec, where, maxw):
    turns = [('D', spec)] if isinstance(spec, str) else [tuple(t) for t in spec]
    for v, t in turns:
        if v not in VOICES: errs.append(f'{where}: voce necunoscută {v}')
    n = sum(words(t) for _, t in turns)
    if n > maxw: errs.append(f'{where}: ascultare prea lungă ({n} cuvinte > {maxw})')
    key = json.dumps({'t': turns, 'v': {v: VOICES[v] for v, _ in turns if v in VOICES}, 'p': TTS}, ensure_ascii=False, sort_keys=True)
    h = hashlib.sha1(key.encode()).hexdigest()[:16]
    manifest[h] = {'turns': [[VOICES.get(v, v), t] for v, t in turns], 'tts': TTS}
    transcript = '<br>'.join((f'<b>{v}:</b> ' if len(turns) > 1 else '') + t for v, t in turns)
    return f'audio/{h}.mp3', transcript

pub, ans, seen = {'missions': []}, {}, set()
for m in MISSIONS:
    key = 'e%d' % m['nr']; probs_pub, probs_ans = [], []
    kinds = [s['kind'] for s in m['sections']]
    if m['nr'] != len(pub['missions']) + 1: errs.append(f'{key}: misiunile trebuie numerotate în ordine')
    if m.get('test') and not m.get('intro'): errs.append(f'{key}: mini-testul are nevoie de intro')
    for need in (('speaking',) if m.get('test') else ('grammar', 'vocab', 'accuracy', 'school', 'speaking', 'pron')):   # mini-testele: doar părți de examen
        if need not in kinds: errs.append(f'{key}: lipsește secțiunea {need}')
    if sum(k.startswith('R') for k in kinds) < 2 or sum(k.startswith('L') for k in kinds) < 2 or sum(k.startswith('W') for k in kinds) != 1:
        errs.append(f'{key}: trebuie ≥2 părți de citire, ≥2 de ascultare și o scriere ({kinds})')
    seen |= set(kinds)
    mc_pos = []
    for si, sec in enumerate(m['sections']):
        html = ''
        if sec.get('rule'): html += f'<div class="rule">{sec["rule"]}' + ('<p class="note" style="margin:6px 0 0"><a href="#gramatica">📘 Toată gramatica pe scurt</a></p>' if sec['kind'] in ('grammar', 'school', 'accuracy') else '') + '</div>'
        if sec.get('text'): html += f'<div class="etext">{sec["text"]}</div>'
        parts_pub, parts_ans, sol = [], [], []
        pp = {'title': sec['title'], 'kind': sec['kind'], 'hints': [], 'tw': False, 'sol': True}
        if sec.get('audio'):
            url, tr = clip(sec['audio'], f'{key} {sec["kind"]}', 320)
            pp['audio'] = url; sol.append(f'<b>Ce s-a auzit:</b><br>{tr}<br>')
        for i, it in enumerate(sec['items']):
            where = f'{key} {sec["kind"]} #{i + 1}'
            p = {'t': it['t'], 'q': it['q'], 'u': '*'}
            a = {'t': it['t'], 'u': '*'}
            if it['t'] == 'mc':
                if not (0 <= it['a'] < len(it['o'])) or len(set(it['o'])) != len(it['o']): errs.append(where + ': variante / răspuns')
                if sec['kind'] in ('L1', 'L2', 'L4', 'R1') and len(it['o']) != 3: errs.append(where + ': la examen sunt 3 variante')
                if sec['kind'] in ('R3', 'R5') and len(it['o']) != 4: errs.append(where + ': la examen sunt 4 variante')
                p['o'] = it['o']; a['v'] = it['o'][it['a']]; a['why'] = it['why']   # explicația: o primește după răspunsul corect
                if sec['kind'] not in ('R2', 'R4'): mc_pos.append(it['a'])
                line = f'{i + 1}. <b>{it["o"][it["a"]]}</b> — {it["why"]}'
                if it.get('audio'):
                    url, tr = clip(it['audio'], where, 70); p['audio'] = url
                    line += f'<br><span class="note">{tr}</span>'
                sol.append(line)
            elif it['t'] in ('txt', 'fix'):
                a['v'] = it['acc']; a['why'] = it['why']
                for x in it['acc']:
                    if not S.check_part(a, x)[0]: errs.append(f'{where}: răspunsul acceptat „{x}” nu trece verificarea')
                if it['t'] == 'fix':
                    p['orig'] = it['q']
                    if S.check_part(a, it['q'])[0]: errs.append(where + ': propoziția greșită trece ca bună')
                    if not all(x[-1] in '.!?' for x in it['acc']): errs.append(where + ': varianta corectă trebuie să aibă punct final')
                sol.append(f'{i + 1}. <b>{it["acc"][0]}</b> — {it["why"]}')
            elif it['t'] == 'write':
                p['min'], p['max'] = it['min'], it['max']; a['check'] = it['check']
                n = words(it['model'])
                if not (it['min'] - 5 <= n <= it['max'] + 10): errs.append(f'{where}: modelul are {n} cuvinte (cerut {it["min"]}–{it["max"]})')
                sol.append(f'<b>Un model ({n} de cuvinte)</b><br>{it["model"]}<br><br><b>Verifică-te:</b><br>' + '<br>'.join('• ' + c for c in it['check']))
            elif it['t'] == 'read':
                if re.search(r'\d', it['q']) or len(it['q'].split()) > 16: errs.append(where + ': propoziția de citit: fără cifre, cel mult 16 cuvinte')
                url, _ = clip(it['q'], where, 20); p['demo'] = url; a['v'] = [it['q']]
                sol.append(f'{i + 1}. {it["q"]}')
            elif it['t'] == 'speak':
                p.update(secs=it['secs'], tips=it['tips'])
                if it.get('img'):
                    if not os.path.exists(os.path.join(HERE, '..', 'server', 'static', it['img'])): errs.append(where + ': lipsește poza ' + it['img'])
                    if not it.get('credit'): errs.append(where + ': poza are nevoie de autor și licență')
                    p['img'], p['credit'] = it['img'], it['credit']
                if not any(x in it['q'] for x in SPEAK_PARTS): errs.append(where + ': spune partea de examen (Partea 1–4)')
                a['check'] = it['check']
                seen.update(x for x in SPEAK_PARTS if x in it['q'])
            else:
                errs.append(where + ': tip necunoscut')
            if it['t'] not in ('write', 'speak', 'read') and not it.get('why'): errs.append(where + ': lipsește explicația')
            parts_pub.append(p); parts_ans.append(a)
        if sec['kind'] in ('L1', 'L2') and not all(x.get('audio') for x in parts_pub): errs.append(f'{key} {sec["kind"]}: fiecare întrebare are nevoie de înregistrarea ei')
        if sec['kind'] in ('L3', 'L4') and not pp.get('audio'): errs.append(f'{key} {sec["kind"]}: lipsește înregistrarea')
        if sec['kind'] in ('R2', 'R3', 'R4', 'R5', 'R6') and not sec.get('text'): errs.append(f'{key} {sec["kind"]}: lipsește textul')
        if sec['kind'] == 'R3' and not (150 <= words(sec['text']) <= 320): errs.append(f'{key} R3: {words(sec["text"])} cuvinte')
        pp.update(html=html, parts=parts_pub)
        probs_pub.append(pp)
        probs_ans.append({'parts': parts_ans, 'sols': {'*': '<br>'.join(sol)}})
    if mc_pos and max(mc_pos.count(k) for k in set(mc_pos)) > 0.5 * len(mc_pos): errs.append(f'{key}: răspunsurile corecte sunt prea des pe aceeași poziție {mc_pos}')
    pub['missions'].append({'nr': m['nr'], 'tema': m['tema'], 'probs': probs_pub, **({'test': True, 'intro': m['intro']} if m.get('test') else {})})
    ans[key] = {'probs': probs_ans}
for i in range(0, len(MISSIONS), 4):   # fiecare ciclu de 4 misiuni acoperă toate părțile examenului
    cyc = set(s['kind'] for m in MISSIONS[i:i + 4] for s in m['sections'])
    cyc |= set(x for m in MISSIONS[i:i + 4] for s in m['sections'] for it in s['items'] if it['t'] == 'speak' for x in SPEAK_PARTS if x in it['q'])
    miss = [k for k in EXAM + SPEAK_PARTS if k not in cyc]
    if len(MISSIONS[i:i + 4]) == 4 and miss: errs.append(f'misiunile {i + 1}–{i + 4} nu acoperă: {miss}')
if errs:
    print('\n'.join('EROARE ' + e for e in errs)); sys.exit(1)
# „Gramatica pe scurt” (planul A3): timpurile, verbele neregulate, regulile din misiuni; și ajutorul la vorbire (A2)
seen_v = set()
for v in IRREGULAR:
    if len(v) != 4 or v[0] in seen_v: errs.append(f'verbe neregulate: {v}')
    seen_v.add(v[0])
for t in TENSES:
    if set(t) != {'name', 'ro', 'tl', 'form', 'use', 'ex', 'ex_ro', 'signals'}: errs.append(f'timpul {t.get("name")}: câmpuri')
if sorted(SPEAK_HELP) != ['1', '2', '3', '4']: errs.append('SPEAK_HELP: părțile 1–4')
pub['ref'] = {'tenses': TENSES, 'irregular': [list(v) for v in IRREGULAR], 'speak': SPEAK_HELP,
              'rules': [{'nr': m['nr'], 'tema': m['tema'], 'kind': s['kind'], 'title': s['title'], 'rule': s['rule']}
                        for m in MISSIONS for s in m['sections'] if s['kind'] in ('grammar', 'school', 'accuracy') and s.get('rule')]}
if errs:
    print('\n'.join('EROARE ' + e for e in errs)); sys.exit(1)
SV = os.path.join(HERE, '..', 'server')
json.dump(pub, open(os.path.join(SV, 'static', 'english.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
json.dump(ans, open(os.path.join(SV, 'english_answers.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
json.dump(manifest, open(os.path.join(SV, 'audio_manifest.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
txt = json.dumps(pub, ensure_ascii=False)
assert '"v":' not in txt and '"acc"' not in txt and '"why"' not in txt and '"model"' not in txt and '"check"' not in txt, 'scurgere de răspunsuri în english.json'
n = sum(len(p['parts']) for m in pub['missions'] for p in m['probs'])
print(f'english OK: {len(pub["missions"])} misiuni, {n} întrebări, {len(manifest)} ascultări → english.json, english_answers.json, audio_manifest.json')
