"""Indiciile pe punct (decizia părintelui, 4 dec 2026): fiecare punct are indiciile lui; un indiciu costă doar la punctul lui
(stele: 3 → 2 → 1, argintii; cristale: 1 → 0,5 → 0,25); ultimul indiciu al unui punct aduce geamăna doar pentru acel punct.
bash tests/run_e2e_pi.sh test_indicii_pe_punct.py"""
import asyncio, json, os, sys, urllib.request
from playwright.async_api import async_playwright
URL = os.environ.get('OLIMP_URL', 'http://127.0.0.1:8099/')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = json.load(open(os.path.join(ROOT, 'server', 'static', 'content.json'), encoding='utf-8'))
fails = []
def ok(c, what):
    print(('OK   ' if c else 'FAIL ') + what, flush=True)
    if not c: fails.append(what)
def api(m, p, b=None, tok=None):
    h = {'Content-Type': 'application/json'}
    if tok: h['Authorization'] = 'Bearer ' + tok
    try:
        with urllib.request.urlopen(urllib.request.Request(URL + p.lstrip('/'), data=json.dumps(b).encode() if b is not None else None, method=m, headers=h)) as r:
            return r.status, json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e: return e.code, {}
bal = lambda: api('GET', '/api/crystals')[1]['balance']

async def main():
    # conținutul: fiecare punct al fiecărei probleme cu mai multe puncte are cel puțin un indiciu
    bad = []
    for nr, f in C['fise'].items():
        for pi, pr in enumerate(f.get('probs', [])):
            us = list(dict.fromkeys(p['u'] for p in pr['parts']))
            if len(pr['hints']) and (not pr.get('hu') or len(pr['hu']) != len(pr['hints']) or set(pr['hu']) != set(us)): bad.append(f'f{nr}/{pi}')
    for b in C['bosses']:
        for pi, pr in enumerate(b['probs']):
            us = list(dict.fromkeys(p['u'] for p in pr['parts']))
            if len(pr['hints']) and set(pr.get('hu') or []) != set(us): bad.append(f's-{b["id"]}/{pi}')
    ok(not bad, f'fiecare punct are indiciile lui (în content.json) {bad[:5]}')
    _, r = api('POST', '/api/setup', {'password': 'luna2027', 'name': 'Robert'}); tok = r['token']
    api('PUT', '/api/settings', {'unlockAll': True}, tok)
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        pg = await (await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True)).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        # --- fișa 2, proba 1: a) <, b) <, c) a < c < b; un indiciu doar la c)
        await pg.goto(URL + '#f2'); await pg.wait_for_timeout(1200)
        ok([await x.get_attribute('data-hint') for x in await pg.locator('#pr0 [data-hint]').all()] == ['0:a', '0:b', '0:c'], 'butoanele de indiciu: câte unul la a), b), c)')
        t = await pg.text_content('#pr0 [data-hint="0:c"]')
        ok('Indiciu c) 1/2' in t and '−1 stea c)' in t, f'eticheta spune punctul și costul ({t.strip()})')
        await pg.click('[data-hint="0:c"]'); await pg.wait_for_timeout(300)
        conf = await pg.text_content('#modalRoot')
        ok('doar la punctul c)' in conf and 'scad la jumătate' in conf, 'confirmarea: costă doar la c), cristalele punctului scad la jumătate')
        await pg.click('#cOk'); await pg.wait_for_timeout(600)
        await pg.click('[data-pick="0:o:0"][data-v="<"]'); await pg.wait_for_timeout(900)
        await pg.click('[data-pick="0:o:1"][data-v="<"]'); await pg.wait_for_timeout(900)
        await pg.click('[data-pick="0:o:2"][data-v="a < c < b"]'); await pg.wait_for_timeout(1200)
        gold = (await pg.text_content('#pr0 h3 .sg')).count('★'); silver = (await pg.text_content('#pr0 h3 .ss')).count('★')
        ok((gold, silver) == (2, 1), f'stelele probei: a) și b) singur (aurii), c) cu un indiciu (argintie) → 2 aurii + 1 argintie ({gold}+{silver})')
        ok(bal() == 2.5, f'cristale: a) 1 + b) 1 + c) 0,5 = 2,5 ({bal()})')
        # --- fișa 1, proba 1: a) are 3 indicii; ultimul aduce geamăna DOAR pentru a)
        await pg.goto(URL + '#f1'); await pg.wait_for_timeout(1200)
        for k in range(3):
            await pg.click('[data-hint="0:a"]'); await pg.wait_for_timeout(300)
            if await pg.locator('#cOk').count(): await pg.click('#cOk')
            await pg.wait_for_timeout(700)
        t = await pg.text_content('#pr0')
        ok('Indiciul 3 a)' in t and 'Toate indiciile a) folosite' in t and 'Indiciu b) 1/2' in t, 'trei indicii la a); la b) nimic folosit')
        await pg.wait_for_timeout(2500)   # progresul se salvează pe server
        st = (((api('GET', '/api/state')[1].get('progress') or {}).get('m') or {}).get('f1') or {}).get('p', {}).get('0', {})
        ok(st.get('tw', {}).get('on') and st['tw'].get('us') == ['a'], f'geamăna pornește doar pentru a) ({st.get("tw", {}).get("us")})')
        ok(st.get('hu') == {'a': 3} and st.get('h') == 3, f'progresul ține minte indiciile pe punct ({st.get("hu")})')
        api('POST', '/api/check', {'key': 'f1', 'pi': 0, 'sc': 'o', 'j': 0, 'val': '4'})
        ok(bal() == 2.75, f'a) după 3 indicii → +0,25 ({bal()})')
        # --- un punct fără niciun ajutor rămâne cu toate stelele, chiar dacă la alt punct a cerut indicii
        await pg.goto(URL + '#harta'); await pg.wait_for_timeout(300); await pg.goto(URL + '#f2'); await pg.wait_for_timeout(1200)
        ok('cu ajutor' in (await pg.text_content('#pr0 h3')), 'proba care a avut un ajutor are eticheta „cu ajutor” (medalia SOLO se pierde)')
        sw = await pg.evaluate('document.documentElement.scrollWidth')
        ok(sw <= 392, f'pe telefon nu depășește lățimea ({sw}px)')
        await pg.screenshot(path='/tmp/indicii_pe_punct.png', full_page=True)
        ok(not errs, 'fără erori JavaScript ' + '; '.join(errs[:3]))
        await b.close()
    print('\nREZULTAT:', 'TOATE TRECUTE' if not fails else f'{len(fails)} EȘUATE'); sys.exit(1 if fails else 0)
asyncio.run(main())
