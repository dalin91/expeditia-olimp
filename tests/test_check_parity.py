"""Etapa 2: verificarea de pe server (Python) trebuie să dea EXACT același rezultat și același mesaj ca vechea
verificare din telefon (JavaScript, păstrată în tests/legacy_check.js). Rulează pe toate punctele (probleme + gemene)
cu răspunsul corect și cu mii de răspunsuri greșite generate.  Cere Node (pe Pi: rulează prin Docker, vezi mai jos).
  python3 tests/test_check_parity.py            # generează cazurile, rulează JS prin node sau docker, compară"""
import json, os, random, subprocess, sys, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'server'))
import server as S
random.seed(2027)
A = json.load(open(os.path.join(ROOT, 'server', 'answers.json'), encoding='utf-8'))
parts = []
for key, a in A.items():
    for pr in a.get('probs', []):
        parts += [p for p in pr['parts'] if p['t'] in S.AUTO_TYPES]
        if pr.get('tw'): parts += [p for p in pr['tw']['parts'] if p['t'] in S.AUTO_TYPES]
def variants(p):
    t, v = p['t'], p.get('v')
    out = ['', 'abc', '0', '1 2', '12.5', ' 7 ', '-3', '1,2,3', '(1,2)', 'da', 'nu', '<', '=', '>']
    if t == 'num':
        out += [str(v), f' {v} ', f'{v:,}'.replace(',', '.'), f'{v:,}'.replace(',', ' '), str(v + 1), str(max(0, v - 1)), f'{v} {v}', f'x={v}', str(v * 10)]
    elif t == 'set':
        out += [', '.join(map(str, v)), ' '.join(map(str, reversed(v))), ', '.join(map(str, v + v)), ', '.join(map(str, v[:-1])), ', '.join(map(str, v + [max(v) + 1]))]
        if p.get('alt'): out += [', '.join(map(str, p['alt']))]
    elif t == 'pairs':
        out += [', '.join(f'({a},{b})' for a, b in v), ', '.join(f'({b},{a})' for a, b in v), ', '.join(f'({a},{b})' for a, b in v[:-1]), ', '.join(f'({a},{b})' for a, b in v) + ', (99,1)', '(1,2']
    elif t == 'str':
        out += list(v) + [' ' + v[0] + ' ', v[0] + '1']
    elif t in ('yn', 'cmp'):
        out += [v]
    elif t == 'mc':
        out += list(p.get('o') or []) + [v]
    elif t == 'arr':
        P = p.get('p') or {}; n = P.get('n') or (P.get('r', 3) * P.get('c', 3) if p['k'] == 'cols' else 9)
        if p['k'] == 'sum2sq':
            out += [f'{x}, {y}' for x in range(0, 40) for y in range(0, 40) if x * x + y * y in (P['n'], P['n'] + 1)][:20] + ['3', '1,2,3']
        else:
            base = list(range(1, n + 1))
            for _ in range(400):
                random.shuffle(base); out.append(', '.join(map(str, base)))
            out += [', '.join(map(str, range(1, n))), ', '.join(map(str, list(range(1, n)) + [1]))]
    return out
cases = [(i, raw) for i, p in enumerate(parts) for raw in variants(p)]
js = open(os.path.join(HERE, 'legacy_check.js'), encoding='utf-8').read()
runner = js + '\nconst I=JSON.parse(require("fs").readFileSync(0,"utf8"));process.stdout.write(JSON.stringify(I.cases.map(([i,r])=>check(I.parts[i],r))));\n'
tmp = os.path.join(HERE, '.parity'); os.makedirs(tmp, exist_ok=True)
open(os.path.join(tmp, 'run.js'), 'w').write(runner)
inp = json.dumps({'parts': parts, 'cases': cases})
if shutil.which('node'):
    out = subprocess.run(['node', os.path.join(tmp, 'run.js')], input=inp, capture_output=True, text=True, check=True).stdout
else:
    out = subprocess.run(['docker', 'run', '--rm', '-i', '-v', tmp + ':/t:ro', 'node:22-alpine', 'node', '/t/run.js'], input=inp, capture_output=True, text=True, check=True).stdout
shutil.rmtree(tmp)
jsr = json.loads(out); bad = 0; nok = 0
for (i, raw), r in zip(cases, jsr):
    jok, jmsg = r[0], (r[1] if len(r) > 1 else "")
    pok, pmsg = S.check_part(parts[i], raw)
    jmsg = jmsg or ''; nok += bool(pok)
    if bool(jok) != pok or (not pok and jmsg != pmsg):
        bad += 1
        if bad <= 15: print('DIFERENȚĂ', parts[i], repr(raw), 'js:', jok, jmsg, '| py:', pok, pmsg)
print(f'puncte {len(parts)}, cazuri {len(cases)}, corecte {nok}, diferențe {bad}')
sys.exit(1 if bad else 0)
