#!/usr/bin/env python3
"""Validează testul de plasare la engleză și scrie server/placement_en.json (GENERAT, conține cheile; serverul nu le trimite copilului)."""
import json, re, sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import placement_en as P

errs = []
ids = set()
for li, L in enumerate(P.LEVELS):
    n = 0
    pos = Counter()
    for s in L['screens']:
        if s['kind'] == 'reading' and not s.get('text'):
            errs.append(f"{L['id']}: ecran de citire fără text")
        if s['kind'] == 'listening' and not s.get('script'):
            errs.append(f"{L['id']}: ecran de ascultare fără script")
        for it in s['items']:
            n += 1
            i = it['id']
            if i in ids:
                errs.append(f'id duplicat {i}')
            ids.add(i)
            if not i.startswith(L['id'] + '-'):
                errs.append(f'{i}: prefix greșit pentru nivelul {L["id"]}')
            if it['skill'] not in ('grammar', 'vocab', 'reading', 'listening'):
                errs.append(f'{i}: skill necunoscut')
            if not it.get('focus'):
                errs.append(f'{i}: lipsește focus')
            t = it['type']
            if t == 'mc':
                o = it['options']
                if len(o) < 3 or len(set(o)) != len(o):
                    errs.append(f'{i}: variante insuficiente sau duplicate')
                if not (0 <= it['answer'] < len(o)):
                    errs.append(f'{i}: answer în afara variantelor')
                pos[it['answer']] += 1
                if '___' not in it['prompt'] and s['kind'] == 'use':
                    errs.append(f'{i}: lipsește ___ în propoziție')
            elif t in ('gap', 'wf', 'kwt'):
                if it['prompt'].count('___') != 1:
                    errs.append(f'{i}: trebuie exact un ___')
                if not it['answers'] or any(a != a.lower().strip() for a in it['answers']):
                    errs.append(f'{i}: răspunsurile acceptate se scriu cu litere mici, fără spații la capete')
                if t == 'gap' and any(' ' in a for a in it['answers']):
                    errs.append(f'{i}: gap = un singur cuvânt')
                if t == 'wf' and not it.get('base'):
                    errs.append(f'{i}: lipsește cuvântul de bază')
                if t == 'kwt':
                    if not it.get('key') or not it.get('first'):
                        errs.append(f'{i}: kwt fără key/first')
                    for a in it['answers']:
                        w = len(a.split())
                        if it['key'].lower() not in a.split() or not 2 <= w <= 5:
                            errs.append(f'{i}: răspunsul kwt trebuie să conțină cuvântul-cheie și să aibă 2–5 cuvinte')
            else:
                errs.append(f'{i}: tip necunoscut {t}')
    if n != 10:
        errs.append(f"{L['id']}: are {n} itemi (trebuie 10)")
    if L['id'] not in P.WRITING_FOR:
        errs.append(f"{L['id']}: fără sarcină de scriere")
    # o singură poziție nu trebuie să domine (copilul ar putea ghici „mereu b”)
    tot = sum(pos.values())
    if pos and max(pos.values()) > tot * 0.6:
        errs.append(f"{L['id']}: răspunsurile corecte stau prea des pe aceeași poziție {dict(pos)}")

for k, w in P.WRITING_FOR.items():
    if w not in P.WRITING:
        errs.append(f'scriere lipsă {w}')

if errs:
    print('\n'.join('EROARE: ' + e for e in errs))
    sys.exit(1)

out = dict(version=1, pass_ratio=P.PASS, levels=P.LEVELS, writing_for=P.WRITING_FOR, writing=P.WRITING,
           rubric=P.RUBRIC, about=P.ABOUT, speaking=P.SPEAKING)
dest = HERE.parent / 'server' / 'placement_en.json'
dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
words = sum(len(re.findall(r"[A-Za-z']+", s.get('text', '') + s.get('script', ''))) for L in P.LEVELS for s in L['screens'])
print(f'placement OK: {len(P.LEVELS)} niveluri, {len(ids)} itemi, {words} cuvinte în texte/înregistrări → {dest.relative_to(HERE.parent)}')
