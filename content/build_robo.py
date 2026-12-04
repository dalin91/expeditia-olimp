"""Construiește server/robo.json (enunțuri, indicii, soluții în text simplu cu LaTeX) din content.latex.json."""
import json, re, html, os
HERE = os.path.dirname(os.path.abspath(__file__))
c = json.load(open(os.path.join(HERE, 'content.latex.json'), encoding='utf-8'))
def plain(s):
    if not s: return ''
    s = re.sub(r'<(span|div) class="(m|md)">(.*?)</\1>', lambda m: ' $' + html.unescape(m.group(3)) + '$ ', s, flags=re.S)
    s = re.sub(r'<br\s*/?>', ' ', s); s = re.sub(r'<li>', ' • ', s); s = re.sub(r'<[^>]+>', '', s)
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()
def pack(p): return dict(statement=plain(p.get('html')), parts=[plain(x['q']) for x in p['parts']], units=[x.get('u', '*') for x in p['parts']],
                         hints=[plain(h) for h in p['hints']], hu=p.get('hu') or [], sol=plain(p.get('sol')))
out = {'f' + nr: [pack(p) for p in f['probs']] for nr, f in c['fise'].items() if 'probs' in f}
out.update({'s-' + b['id']: [pack(p) for p in b['probs']] for b in c['bosses']})
json.dump(out, open(os.path.join(HERE, '..', 'server', 'robo.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('robo.json:', len(out), 'misiuni')
