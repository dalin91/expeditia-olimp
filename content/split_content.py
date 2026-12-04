"""Etapa 2: împarte content.full.json (MathML gata randat) în:
  server/static/content.json  — ce primește telefonul: enunțuri, indicii, puncte, FĂRĂ răspunsuri, soluții, gemene;
  server/answers.json          — doar pe server: răspunsuri, soluții pe puncte, gemene, explicațiile grilelor."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
c = json.load(open(os.path.join(HERE, 'content.full.json'), encoding='utf-8'))
PUB_PART = ('t', 'q', 'u', 'o', 'k', 'p')          # 'p' = parametrii așezărilor (n, sume țintă), fac parte din enunț
def pub_part(p):
    d = {k: p[k] for k in PUB_PART if k in p and p[k] is not None}
    if p.get('c'): d['c'] = pub_part(p['c'])        # pasul de control: întrebarea, fără răspuns
    return d
def priv_part(p):
    d = {k: p[k] for k in ('t', 'u', 'v', 'alt', 'k', 'p', 'o') if k in p and p[k] is not None}
    if p.get('c'): d['c'] = priv_part(p['c'])
    return d
def full_part(p):   # geamăna: întrebare + răspuns (serverul taie răspunsurile când o trimite telefonului)
    d = dict(pub_part(p), **priv_part(p))
    if p.get('c'): d['c'] = dict(pub_part(p['c']), **priv_part(p['c']))
    return d
def pub_prob(pr):
    return dict(html=pr.get('html'), hints=pr['hints'], hu=pr.get('hu'), parts=[pub_part(p) for p in pr['parts']],
                tw=bool(pr.get('tw')), sol=bool(pr.get('sols')))
def priv_prob(pr):
    out = dict(parts=[priv_part(p) for p in pr['parts']], sols=pr.get('sols'))
    t = pr.get('tw')
    if t: out['tw'] = dict(html=t['html'], parts=[full_part(p) for p in t['parts']], sols=t['sols'], map=t['map'])
    return out
pub = dict(planets=c['planets'], fise={}, bosses=[]); ans = {}
for nr, f in c['fise'].items():
    d = {k: f[k] for k in ('nr', 'sapt', 'tema', 'sursa')}
    if 'grid' in f:
        d['grid'] = [dict(q=q['q'], o=q['o'], hint=q['hint']) for q in f['grid']]
        ans['f' + nr] = dict(grid=[dict(a=q['a'], why=q['why']) for q in f['grid']])
    else:
        d['probs'] = [pub_prob(p) for p in f['probs']]
        ans['f' + nr] = dict(probs=[priv_prob(p) for p in f['probs']])
    pub['fise'][nr] = d
for b in c['bosses']:
    pub['bosses'].append(dict({k: b[k] for k in ('id', 'after', 'nr', 'titlu', 'sub', 'link')}, probs=[pub_prob(p) for p in b['probs']]))
    ans['s-' + b['id']] = dict(probs=[priv_prob(p) for p in b['probs']])
S = os.path.join(HERE, '..', 'server')
json.dump(pub, open(os.path.join(S, 'static', 'content.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
json.dump(ans, open(os.path.join(S, 'answers.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
# control: nimic din răspunsuri nu are voie să ajungă în conținutul public
txt = json.dumps(pub, ensure_ascii=False)
for bad in ('"v":', '"alt":', '"why":', '"sols":', '"sol":"', '"a":'):
    assert bad not in txt, 'scurgere în content.json: ' + bad
print('content.json', os.path.getsize(os.path.join(S, 'static', 'content.json')), 'answers.json', os.path.getsize(os.path.join(S, 'answers.json')))
