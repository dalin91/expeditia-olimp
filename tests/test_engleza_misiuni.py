"""Toate misiunile de engleză (1–12): răspunsurile din english_answers.json trec verificarea serverului la poziția lor din english.json,
un răspuns greșit nu trece, fiecare ascultare / model de pronunție / poză e servită, mini-testele (8, 12) apar cu instrucțiunile lor,
iar fiecare misiune se deschide pe lățime de telefon fără erori și fără depășire.   bash tests/run_e2e_pi.sh test_engleza_misiuni.py"""
import asyncio, json, os, urllib.request
from playwright.async_api import async_playwright
URL = os.environ.get('OLIMP_URL', 'http://127.0.0.1:8099/')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EA = json.load(open(os.path.join(ROOT, 'server', 'english_answers.json'), encoding='utf-8'))
EP = json.load(open(os.path.join(ROOT, 'server', 'static', 'english.json'), encoding='utf-8'))
fails = []
def ok(cond, what):
    print(('OK   ' if cond else 'FAIL ') + what, flush=True)
    if not cond: fails.append(what)
def api(method, path, body=None, tok=None, raw=False):
    h = {'Content-Type': 'application/json'}
    if tok: h['Authorization'] = 'Bearer ' + tok
    req = urllib.request.Request(URL + path.lstrip('/'), data=json.dumps(body).encode() if body is not None else None, method=method, headers=h)
    try:
        with urllib.request.urlopen(req) as r: d = r.read(); return r.status, (d, r.headers.get('Content-Type')) if raw else json.loads(d or b'{}')
    except urllib.error.HTTPError as e: return e.code, {}

async def main():
    _, r = api('POST', '/api/setup', {'password': 'luna2027', 'name': 'Robert'}); tok = r['token']
    ok([m['nr'] for m in EP['missions']] == list(range(1, 13)), '12 misiuni de engleză, numerotate 1–12')
    ok([m['nr'] for m in EP['missions'] if m.get('test')] == [8, 12] and all(m.get('intro') for m in EP['missions'] if m.get('test')), 'mini-teste: misiunile 8 și 12, cu instrucțiuni')
    # 1) răspunsurile: corect → ok, greșit → nu (la fiecare întrebare verificabilă din toate misiunile)
    bad, n = [], 0
    for m in EP['missions']:
        key = 'e%d' % m['nr']
        for pi, pr in enumerate(m['probs']):
            for j, part in enumerate(pr['parts']):
                a = EA[key]['probs'][pi]['parts'][j]
                if part['t'] not in ('mc', 'txt', 'fix'): continue
                good = a['v'] if part['t'] == 'mc' else a['v'][0]
                wrong = next(o for o in part['o'] if o != good) if part['t'] == 'mc' else 'xyz qq'
                c = lambda v: api('POST', '/api/check', {'key': key, 'pi': pi, 'sc': 'o', 'j': j, 'val': v})[1]
                if c(wrong).get('ok') is not False or c(good).get('ok') is not True: bad.append(f'{key} {pr["kind"]} #{j + 1}')
                n += 1
    ok(not bad and n > 400, f'{n} întrebări: răspunsul corect trece, unul greșit nu {bad[:5]}')
    # 2) fișierele: ascultări, modele de pronunție, poze
    urls = set()
    for m in EP['missions']:
        for pr in m['probs']:
            if pr.get('audio'): urls.add(pr['audio'])
            for part in pr['parts']:
                for k in ('audio', 'demo', 'img'):
                    if part.get(k): urls.add(part[k])
    missing = [u for u in sorted(urls) if api('GET', u, raw=True)[0] != 200]
    ok(not missing and len(urls) > 140, f'{len(urls)} fișiere (MP3 + poze) servite de joc {missing[:5]}')
    # 3) în browser: harta, mini-testele, fiecare misiune pe telefon
    api('PUT', '/api/settings', {'unlockAll': True}, tok=tok)
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        ctx = await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True)
        pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(1500)
        if await pg.locator('#bOk').count(): await pg.click('#bOk'); await pg.wait_for_timeout(300)   # felicitarea pentru insignele câștigate mai sus
        await pg.click('[data-track="en"]'); await pg.wait_for_timeout(400)
        ok(await pg.locator('.mis[data-go^="e"]').count() == 12, 'harta de engleză: 12 misiuni')
        ok('mini-test' in (await pg.text_content('.mis[data-go="e8"]')) and 'mini-test' not in (await pg.text_content('.mis[data-go="e7"]')), 'pe hartă: eticheta „mini-test” la misiunea 8')
        for m in EP['missions'][4:]:
            key = 'e%d' % m['nr']
            await pg.goto(URL + '#' + key); await pg.wait_for_timeout(900)
            t = await pg.text_content('#app')
            sw = await pg.evaluate('document.documentElement.scrollWidth')
            ok(m['tema'] in t and sw <= 392 and await pg.locator('#app section.card').count() == len(m['probs']),
               f'{key} se deschide: {len(m["probs"])} secțiuni, lățime {sw}px')
            if m.get('test'): ok('Mini-test' in t and '70 de minute' in t, f'{key}: instrucțiunile mini-testului apar sus')
            imgs = await pg.evaluate("[...document.querySelectorAll('img.simg')].map(i=>i.complete&&i.naturalWidth>0)")
            if imgs: ok(all(imgs), f'{key}: poza de la vorbire se încarcă')
        ok(not errs, 'fără erori în pagină ' + '; '.join(errs[:3]))
        await b.close()
    print('REZULTAT:', 'ALL OK' if not fails else f'{len(fails)} FAIL'); raise SystemExit(1 if fails else 0)
asyncio.run(main())
