"""Traseul de engleză: validează english_b1.py și scrie
  server/static/english.json   — PUBLIC (telefonul): reguli, texte, întrebări, FĂRĂ răspunsuri
  server/english_answers.json   — doar pe server: răspunsuri acceptate, explicații, compuneri model
Verifică și că fiecare răspuns acceptat trece prin verificarea serverului, iar propozițiile de corectat NU trec."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'server'))
from english_b1 import MISSIONS
import server as S   # check_part (aceeași verificare ca pe server)

KIND = {'grammar': 'Gramatică', 'vocab': 'Vocabular', 'reading': 'Citire', 'listening': 'Ascultare', 'accuracy': 'Atenție la scris',
        'school': 'Școală', 'writing': 'Compunere'}
words = lambda h: len(re.findall(r"[A-Za-z']+", re.sub(r'<[^>]+>', ' ', h)))
errs = []
pub, ans = {'missions': []}, {}
for m in MISSIONS:
    key = 'e%d' % m['nr']; probs_pub, probs_ans = [], []
    for sec in m['sections']:
        html = ''
        if sec.get('rule'): html += f'<div class="rule">{sec["rule"]}</div>'
        if sec.get('text'): html += f'<div class="etext">{sec["text"]}</div>'
        parts_pub, parts_ans, sol = [], [], []
        for i, it in enumerate(sec['items']):
            where = f'{key} {sec["kind"]} #{i + 1}'
            p = {'t': it['t'], 'q': it['q'], 'u': '*'}
            a = {'t': it['t'], 'u': '*'}
            if it['t'] == 'mc':
                if not (0 <= it['a'] < len(it['o'])) or len(set(it['o'])) != len(it['o']): errs.append(where + ': variante / răspuns')
                p['o'] = it['o']; a['v'] = it['o'][it['a']]
                sol.append(f'{i + 1}. <b>{it["o"][it["a"]]}</b> — {it["why"]}')
            elif it['t'] in ('txt', 'fix'):
                a['v'] = it['acc']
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
                if not (it['min'] <= n <= it['max'] + 15): errs.append(f'{where}: modelul are {n} cuvinte (cerut {it["min"]}–{it["max"]})')
                sol.append(f'<b>Un model ({n} de cuvinte)</b><br>{it["model"]}<br><br><b>Verifică-te:</b><br>' + '<br>'.join('• ' + c for c in it['check']))
            else:
                errs.append(where + ': tip necunoscut')
            if it['t'] != 'write' and not it.get('why'): errs.append(where + ': lipsește explicația')
            parts_pub.append(p); parts_ans.append(a)
        pp = {'title': sec['title'], 'kind': sec['kind'], 'html': html, 'hints': [], 'parts': parts_pub, 'tw': False, 'sol': True}
        if sec.get('audio'):
            pp['audio'] = sec['audio']
            if words(sec['audio']) > 140: errs.append(f'{key} ascultare: prea lungă ({words(sec["audio"])} cuvinte)')
        if sec['kind'] == 'reading' and not (150 <= words(sec['text']) <= 300): errs.append(f'{key} citire: {words(sec["text"])} cuvinte')
        probs_pub.append(pp)
        probs_ans.append({'parts': parts_ans, 'sols': {'*': '<br>'.join(sol)}})
    kinds = [s['kind'] for s in m['sections']]
    if kinds != ['grammar', 'vocab', 'reading', 'listening', 'accuracy', 'school', 'writing']: errs.append(f'{key}: ordinea secțiunilor {kinds}')
    # răspunsurile corecte la grilă să nu fie mereu pe aceeași poziție
    pos = [it['a'] for s in m['sections'] for it in s['items'] if it['t'] == 'mc']
    if max(pos.count(k) for k in set(pos)) > 0.6 * len(pos): errs.append(f'{key}: răspunsurile corecte sunt prea des pe aceeași poziție {pos}')
    pub['missions'].append({'nr': m['nr'], 'tema': m['tema'], 'probs': probs_pub})
    ans[key] = {'probs': probs_ans}
if errs:
    print('\n'.join('EROARE ' + e for e in errs)); sys.exit(1)
SV = os.path.join(HERE, '..', 'server')
json.dump(pub, open(os.path.join(SV, 'static', 'english.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
json.dump(ans, open(os.path.join(SV, 'english_answers.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
txt = json.dumps(pub, ensure_ascii=False)
assert '"v":' not in txt and '"acc"' not in txt and '"why"' not in txt and '"model"' not in txt, 'scurgere de răspunsuri în english.json'
n = sum(len(p['parts']) for m in pub['missions'] for p in m['probs'])
print(f'english OK: {len(pub["missions"])} misiuni, {n} întrebări (cu compunerile) → server/static/english.json + server/english_answers.json')
